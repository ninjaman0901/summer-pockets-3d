"""Generate the local school entry and wooded slope beneath the pool.
Reads frozen baseline only; world terrain outside this school shoulder is not edited.
python tools/build_campus_verge.py ORIGINAL_SCHOOL_PREVIEW OUTPUT_OVERLAY
"""
from pathlib import Path
import math,struct,json,sys,os
import numpy as np
from math import pi,sin,cos
B=Path(sys.argv[1]).resolve(); D=Path(sys.argv[2]).resolve()
GX,GZ=-8.35,20.0
O=D/'assets/village'; O.mkdir(parents=True,exist_ok=True)
A=B/'assets/village'; sys.path.insert(0,str(B/'tools')); os.chdir(B)
from ground_sampler import GLB,sample_field
from lane_ground import project,smooth,mix
import build_lane_upper as art
from build_lane_upper import face,box,beam,tube,shade,lerp
from build_lane_grade import Meshes,grid_faces
art.ORIGIN=np.zeros(3); art.ROT=np.eye(3)
R=np.random.default_rng(398152)
YAW=np.array([-1.,1.,-1.]); ORIGIN=np.array([-297.,26.4,-146.])
def local(v):return (v-ORIGIN)*YAW
def world(v):return v*YAW+ORIGIN
banks=GLB(A/'SchoolBanks.glb')
po=np.array([[-44.15,5.2],[-44.15,28.55],[-17.2,28.55],[-14.18,25.72],[-14.18,24.69]])
# Behind the chamfer, fill is sliced away from stone facing. Lower
# immediately outboard rather than allowing a thin wedge of grass above wall.
before=banks.read('SchoolBank-col')
p=local(before)
x,y,z=p.T
front=28.55-(x+17.2)/(14.18*-1+17.2)*2.83
side=(x> -18.8)&(x< -14.3)&(z>front+.18)&(z<31.25)
factor=smooth(-18.8,-17.45,x)*smooth(31.25,29.7,z)*smooth(front+.18,front+.62,z)
before[side,1]=(y-(y+4.17).clip(0,None)*factor)[side]+ORIGIN[1]
grade=json.loads((A/'school_grade.json').read_text())
CLIMB=local(np.asarray(grade['climb']))
d,q=project(x,z,CLIMB)
# Sculpt the shoulder on the forest side, shaped from the already baked
# approach. Add relief only off the first 4m of the retained trail edges.
window=smooth(-5.,4.8,x)*smooth(44.5,37.,x)*smooth(26.7,34.95,z)*smooth(48.84,39.26,z)*smooth(3.97,6.55,d)
rise=window*(2.74+1.44*np.cos(.24*x-.437*z)+.37*np.cos(x*.56+z*.19))
# Highest rocky outwash beneath the canopy reads as part of the slope.
# Leave the road's whole shoulder clear and do not alter its position or
# grade. Retain the opening over the coastal roof district at x -11.
bulge=smooth(-8.45,-1.17,x)*smooth(42.,35.9,x)*smooth(36.8,41.4,z)*smooth(52.55,46.51,z)*smooth(4.82,6.92,d)
base_rock=np.maximum(0.,-2.84+1.99*np.sin(.151*x-.194*z)+.96*np.cos(x*.431+z*.19)-y-rise)
rise+=bulge*base_rock
before[:,1]+=rise.astype(before.dtype)
# Lumpy bank against the retaining foot, but inside the exterior shoulder,
# not through the faced slope. Midpoints alternate with exposed rock.
left=(x< -44.35)&(x> -46.5)&(z>5.2)&(z<28.7)
lip=(x< -14.96)&(x> -43.91)&(z>front+.76)&(z<front+5.59)
max_y=-4.25+.225*np.sin(x*.84+z*.56)
w=smooth(front+5.59,front+2.29,z)
before[lip,1]=np.maximum(before[lip,1],ORIGIN[1]+mix(y,max_y,w)[lip])
before[left,1]=np.minimum(before[left,1],ORIGIN[1]+max_y[left])
# Regular green ground below the remaining isolated higher wall. Room for
# the path curve remains continuous around both trees and new ash-grey apron.

# Tiny bare shoulder at left-front foot of the limestone wall remains on the
# older base terrain; only hillside colors and leaves overpaint it.
banks.save(O/'SchoolBanks.glb')
p=local(before)
xs=np.unique(p[:,0]);zs=np.unique(p[:,2])
map_y=np.full((len(xs),len(zs)),np.nan)
map_y[np.searchsorted(xs,p[:,0]),np.searchsorted(zs,p[:,2])]=p[:,1]
grade=json.loads((A/'school_grade.json').read_text())
CLIMB=local(np.asarray(grade['climb']))
ROUTE=local(np.asarray(grade['route']))
def bank(x,z):return np.nan_to_num(sample_field(map_y,xs,zs,x,z),nan=-16.)
# A road-matched gray standing apron, tapering to the school approach. Use
# topology with a crowned surface, no lip at the old gray gate slab.
# Edges are softened into native ground with an undercut concealed by moss.
def grey_road():
    m=Meshes()
    X,Z=np.meshgrid(np.arange(-17.2,-3.05,.19),np.arange(19.973,36.15,.18),indexing='ij')
    d,h=project(X,Z,CLIMB)
    edge_w=-14.15 + .23*np.sin(Z*.88)
    edge_e=-4.34-.45*(Z-20.)+.41*np.sin(Z*.57)
    taper=smooth(31.3,36.1,Z)
    yflat=np.minimum(.041,h+.043)-.011*np.abs(X+10.8)/3.83
    lip=smooth(-.21,.43,np.minimum(X-edge_w,edge_e-X))
    road_d=1.52-d
    local_width=mix(lip,smooth(.035,.31,road_d),taper)
    u=(np.minimum(X-edge_w,edge_e-X)>-.62)&(Z<32.18)
    u|=(d<1.52)&(Z<35.85)
    # A crown and grey/sand transition, same player test anchors at the gate.
    Y=np.where(d<1.55,np.maximum(yflat,bank(X,Z)),mix(bank(X,Z)+.012,yflat,local_width))
    Y-=.063*(1.-local_width)
    Y-=.084*smooth(34.18,36.08,Z)
    n=.042*np.sin(X*.7+Z*.84)+.019*np.sin(3.*X+Z*.78)
    gray=np.array([.475,.465,.448])*(1.+n[:,:,None])
    soil=np.array([.385,.388,.343])*(1.+n[:,:,None])
    col=mix(soil,gray,local_width[:,:,None])
    f=grid_faces(X.shape);f=f[u.ravel()[f].all(axis=1)]
    m.add('GateRoad-col',np.stack((X,Y,Z),axis=2),f,col)
    m.save(O/'CampusEntryGround.glb')
grey_road()
# Textured coarse concrete lamellae cast on the batter, with a separate cap.
def retaining(aa,bb):
    ax,az=aa;bx,bz=bb;t=np.array(bb)-np.array(aa);L=np.linalg.norm(t);t/=L
    nx,nz=-t[1],t[0]
    # Orientation starts away from the gym: left face west, front face south.
    min1=-6.33;min2=-6.33
    if ax==bx and ax== -14.18:min2=-.62
    def p(u,v,relief=0):
        h=.151-v
        out=.095*v+relief
        return(ax+t[0]*u+nx*out,h,az+t[1]*u+nz*out)
    height=.151-min1;height2=.151-min2
    base=[p(0,height),p(L,height2),p(L,0),p(0,0)]
    face('RetainingStone','a7a39a',base)
    face('PoolOuterSupport-colonly','000000',base[::-1])
    # Modules frame each pocket with actual cast relief and deep groove. At a
    # segment break, individual cells clip to a generatrix instead of overhanging.
    w=.608; hv=.413
    for j,v in enumerate(np.arange(.275,max(height,height2),hv)):
        for u in np.arange(.328+w*.5*(j%2),L-.3,w):
            if u-w*.475<0 or u+w*.475>L or v+hv*.92>height+(height2-height)*u/L:continue
            poly=[(u-w*.475,v),(u,v-hv*.89),(u+w*.475,v),(u,v+hv*.89)]
            near=[p(i,j,.054) for i,j in poly]
            lip=[p(u+(i-u)*.922,v+(j-v)*.922,.105) for i,j in poly]
            inset=[p(u+(i-u)*.726,v+(j-v)*.726,.056) for i,j in poly]
            tones=['e2dbce','c9c0b6','aa9f91','cbc2b6']
            for k in range(4):
                l=(k+1)%4;s=R.uniform(.90,1.075)
                face('RetainingStone',shade(tones[k],s),[near[k],near[l],lip[l],lip[k]])
                face('RetainingStone',shade(tones[(k+2)%4],s*.93),[lip[k],lip[l],inset[l],inset[k]])
                face('RetainingStone',shade('bdb4a6',s),[inset[k],inset[l],p(u,v,.014)])
    beam('RetainingStone','dcd7ca',p(0,-.003,.016),p(L,-.003,.016),.084,.226)
    beam('RetainingStone','b4aea4',p(0,.11,.123),p(L,.11,.123),.037,.022)
for a,b in zip(po[:-1],po[1:]):retaining(a,b)
# Uneven weathered stone gateposts, smooth cap and genuine swing leaves.
def pier(x):
    g='GatePiers'
    h=1.785;z=GZ
    box(g,'a8a49a',(x,.815,z),(.72,1.95,.72),hit=True)
    box(g,'b8b3a7',(x,.08,z),(.78,.192,.78))
    box(g,'d0cbc2',(x,1.79,z),(.83,.09,.83))
    for s in [-1.,1.]:
        # The cap is dressed stone, sloping in four faces under a flat tip.
        w=.405;v=.264
        face(g,'d5d1c8',[(x-w,1.825,z+s*w),(x+w,1.825,z+s*w),(x+v,2.026,z+s*v),(x-v,2.026,z+s*v)] if s>0 else [(x+w,1.825,z+s*w),(x-w,1.825,z+s*w),(x-v,2.026,z+s*v),(x+v,2.026,z+s*v)])
        face(g,'c2beb4',[(x+s*w,1.825,z+w),(x+s*w,1.825,z-w),(x+s*v,2.026,z-v),(x+s*v,2.026,z+v)] if s>0 else [(x+s*w,1.825,z-w),(x+s*w,1.825,z+w),(x+s*v,2.026,z+v),(x+s*v,2.026,z-v)])
    box(g,'d8d4ca',(x,2.027,z),(.525,.049,.525))
    # Thin block rebates on side faces do not protrude into the capsule.
    for row in range(5):
        y=.192+row*.306
        cuts=[-.359,-.046+.112*(row%2),.358]
        for lo,hi in zip(cuts,cuts[1:]):
            for s in [-1.,1.]:
                box(g,shade('b6b0a2',R.uniform(.76,1.24)),(x+(lo+hi)/2,y+.136,z+s*.361),(hi-lo-.015,.287,.022))
                box(g,shade('b3aca0',R.uniform(.82,1.21)),(x+s*.361,y+.136,z+(lo+hi)/2),(.022,.286,hi-lo-.015))
for x in (GX-3.24,GX+3.24):pier(x)
# Both aligned wings extend into equivalent boundary ground; paths in the
# old courtyard remain unchanged. Only the double-leaf break is walkable.
g='GatePiers';rail='ForecourtRail'
for lo,hi in [(-14.23,GX-3.3),(GX+3.3,35.1)]:
    box(g,'ada79c',((lo+hi)*.5,.133,GZ),(hi-lo,.276,.43),hit=True)
    box(g,'c7c2b7',((lo+hi)*.5,.277,GZ),(hi-lo+.05,.059,.51))
    box(rail,'62696a',((lo+hi)*.5,1.09,GZ),(hi-lo,.049,.063))
    for x in np.linspace(lo+.028,hi-.028,max(2,round((hi-lo)/.234))):
        box(rail,'747675',(x,.697,GZ),(.029,.775,.031))
    for x in np.linspace(lo+.046,hi-.046,max(2,round((hi-lo)/2.41))):
        box(rail,'777a76',(x,.702,GZ),(.068,.836,.082))
    box('CourtBoundary-colonly','000000',((lo+hi)*.5,.813,GZ),(hi-lo,.79,.05))
leaves={'GateLeftLeafRoot':(GX-2.838,.029,GZ),'GateRightLeafRoot':(GX+2.838,.029,GZ)}
def leaf(sign,g):
    coal='514a43'; length=2.799;h=1.365
    for u in [0.,length]:
        box(g,coal,(u*sign,.733,0),(.066,1.318,.067))
    for y in [.127,h]:
        box(g,'665e56',(length*.5*sign,y,0),(length+.059,.065,.072))
    for i in range(16):
        u=.115+(length-.23)*i/15
        box(g,shade('514d46',R.uniform(.86,1.215)),(u*sign,.745,.0),(.044,1.261,.042))
    # Pivot axle, positive stop and latch against the post.
    tube(g,'353633',(0,.773,0),(0,1.41,0),.045,8)
    box(g,'737169',((length-.055)*sign,.829,.065),(.085,.144,.065))
    box('GateWalkCollision'+('L' if sign>0 else 'R')+'-colonly','000000',(length*.5*sign,.745,0),(length+.049,1.304,.07))
leaf(1,'GateLeafLeft');leaf(-1,'GateLeafRight')
# Dense foreground trees are individually rooted to this bank, never on the
# walk or the scenic opening. Crown cards are passed to the orchard shader.
greens=[]
def oak(x,y,z,h,seed,drift=(0.,0.)):
    # Keep the ordinary player's lower-settlement viewing corridor between
    # the flanking crowns. Do not cut the grove visible from the aerial angle.
    if z>31.8 and z<53. and -22.1-.065*(z-32.)<x<-7.5+.09*(z-32.):
        h=min(h,max(1.05,1.1-.205*(z-30.48)-y))
        if h<2.23:
            sprouts(x,y,z,h*.62)
            return

    tilt=R.uniform(-.52,.52,2)+np.asarray(drift);yaw=R.uniform(0,pi*2)
    n=int(R.integers(7,11));reach=h*R.uniform(.28,.39)
    start=np.array([x,y-.45,z]);joint=np.array([x+tilt[0],y+.61*h,z+tilt[1]])
    tube('ForestBark',('665a49','7a6d58','5d5148')[seed%3],start, joint,.035*h,8,.013*h)
    for k in range(n):
        a=yaw+2.399963*k;r=reach*R.uniform(.46,1.06)*(1.-.48*k/n);dx=r*cos(a);dz=r*sin(a)
        center=joint+np.array([dx,h*(.04+.30*k/n)+R.uniform(-.27,.28),dz])
        tube('ForestBark','746256',lerp(start,joint,.61+.37*k/n),center,.012*h,6,.004*h)
        r0=R.uniform(.175,.276)*h
        greens.append([*world(center),r0,r0*R.uniform(.67,.91),r0*R.uniform(.81,1.16)])
        if k%2==1:
            center+=np.array([.196*h*cos(a+.48),.087*h,.196*h*sin(a+.48)])
            greens.append([*world(center),r0*.698,r0*.506,r0*.659])
    greens.append([*world(joint+[0,.39*h,0]),.252*h,.2*h,.235*h])
def sprouts(x,y,z,h):
    for k in range(3):
        v=R.uniform(-.54,.54,2)*h; r=h*R.uniform(.67,1.02)
        greens.append([*world(np.array([x+v[0],y+r*.65,z+v[1]])),r,r*.68,r*.87])
# Replace large ornamental specimens with a coherent canopy following the
# side of the same embankment. Irregular lobes are 3D spray positions, not
# a screen overlay; cluster heights fall below and blend into lower island woodland.
kept=[]
for q in json.loads((A/'school_green.json').read_text()):
    x,y,z=local(np.array(q[:3]))
    if -55.5<x<44.5 and 20.5<z<53.5:
        if x>-6.35 or (-9.3<x<-6.35 and 26.3<z<31.65) or z>37. or x<-43.8 or (-14.3<x<-10.2 and z>32.5):
            continue
    kept.append(q)
for row,n in enumerate(np.arange(24.8,53.6,2.72)):
    for j,r in enumerate(np.arange(-48.6,44.5,2.71)):
        x=r+(.81 if row%2 else -.42)+R.uniform(-.65,.65)
        z=n+R.uniform(-.88,.88)
        if x< -44.55 and z<28.82:continue
        if x>=-44.55 and x< -14.7 and z<31.34: continue
        if x>=-14.7 and x< -5.85 and z<37.22: continue
        if x>-5.85 and z<28.65+1.717*cos(.129*x+.5): continue
        # No new crown occlusion in the older normal-height gate lookback.
        if z<45.5 and x>-23.5 and x< -8.2: continue
        if z<38.6 and -9.12<x<-3.72: continue
        d,h=project(float(x),float(z),CLIMB)
        rise=R.uniform(3.7,6.07) if z<37.4 else R.uniform(6.41,10.52)
        if x<-14.70 and z<38:rise*=.84
        if z>40.5:rise+=R.uniform(1.8,3.5)
        if d<2.26+.287*rise:
            if d>2.4: sprouts(x,bank(x,z),z,R.uniform(.41,1.19))
            continue
        if x>32. and z<35.:rise*=.88
        y=bank(x,z)
        if y<-20: continue
        if R.random()<.21:sprouts(x,y,z,R.uniform(.75,1.65))
        else:oak(x,y,z,rise,j+row)
# Low evergreen undercanopy overlaps at the foot of the terrace, not
# ornamental shrubs in an island of turf. Tall outer lobe hides the near
# horizontal extent of the switchback when looking down from the source angle.
for x,z,h in [
 (-22.3,40.78,10.44),(-19.43,40.46,10.17),(-16.11,41.35,12.5),(-13.37,42.47,12.2),(-9.5,43.0,13.15),
 (-9.3,46.55,13.12),(-6.43,42.55,12.52),(-4.35,41.82,12.26),(-2.7,42.86,14.1),(0.04,41.2,11.92),
 (2.5,42.8,13.6),(4.32,42.39,12.43),(6.07,41.83,12.08),(8.8,41.02,13.63),(12.1,40.58,12.54),(14.19,41.83,12.41),
 (1.33,38.83,6.8),(4.73,38.52,7.41),(6.52,38.91,7.72),(9.08,39.83,8.17),(11.51,37.77,8.16),(15.33,37.95,8.43),
 (-3.33,34.81,5.22),(-2.62,36.94,6.02),(-.04,35.98,5.55),(2.49,35.24,5.1),(4.32,36.03,5.0),(9.11,36.17,5.39),
 (-24.21,36.74,5.19),(-21.45,37.87,5.09),(-18.79,38.07,5.28)]:
    d,_=project(float(x),float(z),CLIMB)
    if d>3.18:oak(x,bank(x,z),z,h,int(abs(x)*561))
for z in np.arange(38.,44.8,1.18):
    for x in np.arange(-19.20,30.45,1.54):
        d,_=project(float(x),float(z),CLIMB)
        if d>2.35:sprouts(x,bank(x,z),z,R.uniform(1.01,2.34))
# Bring a shared canopy lip into the lens between the near pool wall and
# the true hill shoulder. These are lower-side forest plants, never props
# atop the courtyard hard pad. 
for x,z,h in [
 (-23.2,39.15,5.94),(-20.8,39.49,5.43),(-20.2,41.66,8.4),(-18.99,36.62,5.0),(-17.81,38.10,5.23),
 (-16.83,36.94,6.73),(-14.95,39.10,6.75),(-13.85,38.65,6.41),
 (-3.8,33.65,8.38),(-.75,33.11,7.82),(1.5,33.8,8.94),(3.83,34.86,8.43),(6.71,34.92,9.68),
 (8.89,33.68,8.48),(11.25,34.44,9.7),(13.6,33.96,9.1),(16.31,33.49,10.32),(18.55,33.66,10.78),(21.4,33.87,10.53),
 (-4.65,39.62,11.92),(-1.38,39.34,11.15),(1.0,39.12,11.28),(3.4,39.66,9.98),(5.72,40.01,10.2),(8.111,39.10,9.98),
 (10.68,40.03,10.8),(14.34,39.80,11.05),(17.35,40.19,12.08)]:
    d,_=project(float(x),float(z),CLIMB)
    if d>3.85:oak(x,bank(x,z),z,h,int(abs(x)*353))
for z in [31.8,33.64,35.47,37.29]:
    for x in np.arange(-42.9,-16.92,1.42):
        d,_=project(float(x),float(z),CLIMB)
        if d>2.69:
            h=R.uniform(1.37,3.7)+.12*(z-31.8)
            sprouts(x,bank(x,z),z,h)
# Offset evergreen break line behind the near switchback so that the
# silhouette covers branches and shaded grass, without reaching the facade.
for x,z,h in [(.98,29.1,8.49),(2.22,29.5,8.9),(4.3,29.2,8.58),(5.49,30.1,9.77),(6.21,29.35,10.89),
 (8.51,30.5,11.36),(11.26,30.1,10.88),(13.84,28.8,10.33),(16.31,29.42,10.98),(19.61,30.35,11.79),
 (22.35,29.31,10.62),(25.15,28.89,10.85),(29.58,30.96,11.67),(32.76,29.87,10.45),(35.2,30.6,11.73)]:
    d,_=project(float(x),float(z),CLIMB)
    if d>3.42:oak(x,bank(x,z),z,h*.925,int(abs(x)*211))
# Screen-height shoulder understory mixes saplings and billowing shrubs
# below the large boughs. The central olive break is managed by the old way.
for x,z,h in [(1.4,36.8,6.9),(3.55,36.2,7.1),(5.08,36.6,7.46),(7.21,37.3,7.89),
 (9.2,37.5,8.23),(11.08,36.8,7.45),(13.76,37.3,8.04),(15.99,38.1,8.65),(18.34,37.7,9.04),
 (20.24,38.53,9.69),(22.67,38.26,10.38),(25.79,38.65,9.41),(28.58,39.06,9.62),
 (6.22,40.14,7.21),(9.8,41.2,8.11),(11.75,41.45,8.14),(13.8,41.07,8.52),(15.54,42.2,8.64),
 (18.22,42.2,9.18),(20.18,41.,8.91),(23.31,41.9,9.02),(25.74,42.1,9.86),(29.12,42.91,9.44),
 (10.59,44.1,9.74),(14.88,44.75,10.44),(17.28,44.25,10.91),(20.12,43.77,10.34),(24.25,44.9,10.85)]:
    d,_=project(float(x),float(z),CLIMB)
    if d>3.46:oak(x,bank(x,z),z,h,int(abs(x)*497))
for x in np.arange(2.2,39.6,1.67):
    for z in [36.8,38.7,40.6,42.56,44.22]:
        u=x+R.uniform(-.6,.66); v=z+R.uniform(-.49,.58)
        d,_=project(float(u),float(v),CLIMB)
        if d>2.85:sprouts(u,bank(u,v),v,R.uniform(1.36,2.82))
# Final viewpoint fit: smaller interlocking crowns below the upper
# established grove. Leaning limbs clear the original walking capsule.
for x,z,h,xx,zz in [
 (-3.2,31.01,3.31,.3,.28),(-2.04,30.6,4.34,.16,.65),(-.76,30.7,4.93,.23,.79),
 (1.51,30.62,5.32,-.17,.97),(3.46,30.67,5.54,-.19,1.13),(5.52,30.76,5.64,.13,.99),(7.71,30.7,5.91,-.2,1.14),(9.72,31.,5.81,.04,1.22),
 (-2.98,36.69,5.96,-1.45,-1.33),(-1.0,36.95,8.4,-.57,-1.64),
 (1.,36.93,8.88,-.33,-1.39),(3.14,36.94,9.08,-.34,-1.64),(5.63,37.01,9.6,-.08,-1.65),(7.96,36.97,9.6,-.21,-1.52),(9.89,37.14,9.73,-.16,-1.38),
 (1.52,39.48,15.85,-.2,.33),(3.65,39.73,16.29,-.29,.23),(6.0,39.6,15.83,-.19,.12),
 (-3.9,36.63,4.64,-.11,-.74),(-3.62,38.02,6.37,-.33,-.12)]:
    d,_=project(float(x),float(z),CLIMB)
    if d>2.67:oak(x,bank(x,z),z,h,int(abs(x)*487),(xx,zz))
# Low fine plants, each off the capsule's road margins.

for i in range(128):
    x,z=R.uniform(-5.4,39),R.uniform(25.5,43)
    d,h=project(float(x),float(z),CLIMB)
    if d>2.6 and (x>=-1.85 or z>37.):sprouts(x,bank(x,z),z,R.uniform(.42,1.02))
(O/'school_green.json').write_text(json.dumps(kept,separators=(',',':'))+'\n')
(O/'campus_crowns.json').write_text(json.dumps(np.asarray(greens).round(3).tolist(),separators=(',',':'))+'\n')
# Add pivot parents to GLB without touching raw vertex/normal arrays. Each
# independently translatable x=0 mesh shares the swing pivot and its collision.
raw=O/'CampusVerge.glb'; art.export(raw)
b=raw.read_bytes();n=struct.unpack_from('<I',b,12)[0];m=json.loads(b[20:20+n]);tail=b[20+n:]
for tag,translation in leaves.items():
    suffix='Left' if 'Left' in tag else 'Right'
    coll='L' if suffix=='Left' else 'R'
    kids=[i for i,h in enumerate(m['nodes']) if h['name'] in ('GateLeaf'+suffix,'GateWalkCollision'+coll+'-colonly')]
    assert len(kids)==2
    for k in kids:m['scenes'][0]['nodes'].remove(k)
    m['scenes'][0]['nodes'].append(len(m['nodes']))
    m['nodes'].append({'name':tag,'translation':translation,'children':kids})
for mat in m['materials']:
    mat['doubleSided']=True
j=json.dumps(m,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
raw.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(tail),len(j),b'JSON')+j+tail)
print('canopy anchors',len(greens),'retained previous',len(kept))
