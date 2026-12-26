"""Localized east coast, shrine terraces and beach at the light. All coordinates XYZ."""
from pathlib import Path
import json,math
import numpy as np
from ground_sampler import GLB,grid,sample_field,XS,ZS
root=Path(__file__).resolve().parents[1]
source=root/'source_blender/cape'
out=root/'assets/village'
def read(k):return json.loads((source/(k+'.json')).read_text())
def save(k,obj):(out/(k+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')
def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def resample(path,spacing=.53):
    p=np.array(path)
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,::2],axis=0),axis=1))]
    t=np.linspace(0,lengths[-1],math.ceil(lengths[-1]/spacing)+1)
    return np.stack([np.interp(t,lengths,col) for col in p.T],axis=1)
def closest(path,x,z):
    dist=np.full_like(x,1.e5,dtype=float);height=np.zeros_like(dist)
    for (a,b,c),(u,v,w) in zip(path,path[1:]):
        dx,dz=u-a,w-c
        t=np.clip(((x-a)*dx+(z-c)*dz)/(dx*dx+dz*dz),0,1)
        d=np.hypot(x-a-dx*t,z-c-dz*t)
        height=np.where(d<dist,b+(v-b)*t,height)
        dist=np.minimum(dist,d)
    return dist,height

g=GLB(source/'ground.glb')
cfg=read('terrain_contract')
vertices=g.read('IslandGround-col')
before=grid(vertices)
mask=(vertices[:,2]>174)&(vertices[:,0]>-145)
x,y,z=vertices[mask].astype(float).T
route=np.array(cfg['lighthouse_spur_xyz'])
cliff=route[(route[:,2]>181)&(route[:,2]<247)]
coastx=np.interp(z,cliff[:,2],cliff[:,0])
grade=np.interp(z,cliff[:,2],cliff[:,1])
# A narrow bench carries the guard rail, beyond it a steep sea wall.
u=x-coastx
edge=ease(181,194,z)*ease(247,237,z)
y=lerp(y,np.minimum(y,grade-1.48*np.clip(u-2.55,0,5)),edge*ease(1,3,u))
y=lerp(y,grade+4.5*ease(1.5,6.6,-u),edge*ease(12,6,-u)*ease(3,2,u))
# Retain the loop around the wooded knoll. Its final descent meets the keeper's lawn.
q=ease(259,292,z)
y=lerp(y,np.minimum(y,4.65+1.65*np.cos((z-282)*.14)+.64*np.sin(x*.23)),q)
pad=np.maximum(abs(x+66)-8,abs(z-322)-8)
y=lerp(y,4.5,1-ease(0,6,pad))
# Small coves under the cliff. The approach bends to the right as the light appears.
shore=np.interp(z,[253,268,280,293,304,311,318,328,339,350],[-42,-51,-48,-46,-45,-45.1,-46.9,-51.5,-48,-38])
inland=shore-x
sea_weight=ease(250,266,z)*ease(353,344,z)
# Rounded tip: the beach turns behind the lighthouse instead of meeting
# the original rectangular grid boundary in a pointed sand spit.
inland=lerp(inland,np.minimum(inland,8.6-np.hypot(np.maximum(x+59,0),np.maximum(z-325,0)*.72)),ease(323,329,z)*ease(-78,-60,x))
# A continuous crescent of pale sand: don't retain old submerged grid triangles.
y=lerp(y,np.clip(inland*.24,-3.6,4.6),sea_weight*ease(14,6,inland))
y=lerp(y,np.minimum(y,(337-z)*.52),ease(329,335,z))
# Keep the rounding local; don't alter the existing coast further west.
y=lerp(y,np.minimum(y,(336.8-z)*.46),ease(329,334,z))
# Shrine: a switchback avoids the steep fall line. Local +Z points at the actual tower axis.
gate=np.array([-102.,34.,210.])
light=np.array([-69.32,4.5,323.53])
f=(light-gate)[::2]; f/=np.linalg.norm(f)
r=np.array([f[1],-f[0]])
def pos(a,b):return [gate[0]+r[0]*a+f[0]*b,gate[1],gate[2]+r[1]*a+f[1]*b]
du=(x-gate[0])*r[0]+(z-gate[2])*r[1]
dv=(x-gate[0])*f[0]+(z-gate[2])*f[1]
yard=np.maximum(abs(du)-9,abs(dv+5)-10)
y=lerp(y,34,1-ease(.5,8,yard))
start=route[np.argmin(abs(route[:,2]-208))]
climb=[start.tolist(),[-61,6,203],[-69,9.5,195],[-78,13.4,190],[-91,18.6,185],[-104,23.6,182],[-116,28,184],[-122,30.6,190],[-120,32.6,197],pos(-9,-3),pos(0,-3)]
asc,hy=closest(climb,x,z)
y=lerp(y,hy,1-ease(2.35,7.8,asc))
# Optional path to the water and back through a strip of white sand.
stairs=[pos(0,0),pos(0,2),pos(0,12),pos(0,26),[-90,10.64,251],[-89,5.4,263]]
for j,pair in enumerate(stairs[:4]):pair[1]=[34,33.58,28.2,20.7][j]
sd,sy=closest(stairs,x,z)
y=lerp(y,np.minimum(y,sy),ease(16,3,sd)*ease(-1,2,dv))
y=lerp(y,sy,1-ease(2.1,7,sd))
branch=[[-52.36,3.36,307.4],[-49.25,2.93,308.8],[-48.65,1.1,313.9],[-50,.78,317.9]]
sand,hb=closest(branch,x,z)
y=lerp(y,hb,1-ease(1.6,3.1,sand))
# Maintain a predictable walkable crossfall on the main path.
road=route[route[:,2]>=178].copy()
road[:,1]=np.interp(road[:,2],[178,194,209,228,240,254,266,278,286,293,301,309,315,318],[3.83,3.93,4.1,4.28,4.39,4.7,5.5,6.68,6.35,4.56,3.2,3.4,4.5,4.5])
rd,rh=closest(road[::2],x,z)
y=lerp(y,rh,1-ease(2.26,4.7,rd))
# Allow a granite foot under the light, rather than a fluorescent sand cliff.
y=lerp(y,4.5,1-ease(.1,3.5,pad))
y=lerp(y,hb,(1-ease(1.8,3.65,sand))*ease(1.45,3.6,rd))
# Carry the descending path into the existing flat trail without a steep last riser.
y=lerp(y,np.minimum(sy,rh+np.maximum(rd-.9,0)*.55),ease(245,250,z)*(1-ease(2.1,4.1,sd))*ease(264,261,z))
y=lerp(y,rh,(1-ease(3.45,5.2,rd))*edge*ease(204,200,z)*ease(-.4,-1,u))
# The uphill lip must be below the wall all the way around the curve.
y=lerp(y,rh,(1-ease(3.55,5.45,rd))*edge*ease(-.4,-1,u)*ease(4.6,2.1,asc))
# Measure perpendicular to the bend, not along the east/west axis. Keep all grid
# triangles below the pitched revetment; raise shoulders behind its coping.
section=ease(186,192,z)*ease(243,237,z)*ease(-.4,-.9,u)
sill=rh-.09+4.24*ease(3.35,5.85,rd)
side=ease(2.70,4.88,asc)
y=lerp(y,sill,section*(1-ease(5.7,7.95,rd))*side)
# The concrete beach footway joins the spur across a retained grass lip.
vertices[mask,1]=y
post=grid(vertices)
def height(x,z):return sample_field(post,XS,ZS,x,z)
# Recompute normals without changing terrain indices or material slots.
faces=g.read('IslandGround-col','indices')
normal=g.read('IslandGround-col','NORMAL')
a,b,c=vertices[faces].transpose(1,0,2)
face=np.cross(b-a,c-a)
sn=np.zeros_like(vertices)
for col in faces.T:np.add.at(sn,col,face)
sn/=np.maximum(1.e-6,np.linalg.norm(sn,axis=1)[:,None])
normal[mask]=sn[mask]
rgb=g.read('IslandGround-col','COLOR_0')
colors=rgb[mask].copy()
colors[(inland<12)&(z>267)&(z<338)]=[.51,.433,.317]
colors[(inland<12)&(z>267)&(z<338)&(y>1.65)]=[.263,.271,.224]
colors[(y>1.7)&(inland>=8.5)&(z>260)]=[.228,.379,.11]
colors[((u>2.1)&(edge>.25))|((section>.24)&(rd<5.)&(asc>2.4))]=[.28,.29,.263]
colors[yard<.35]=[.56,.483,.352]
colors[(asc<1.2)|(sd<1.2)]=[.47,.404,.31]
colors[sand<1.28]=[.48,.413,.311]
rgb[mask]=colors
walk=g.read('HeadlandFootpath')
idx=walk[:,2]>175
walk[idx,1]=height(walk[idx,0],walk[idx,2])+.059
assert np.isfinite(walk).all()
g.save(out/'ground.glb')
route[:,1]=height(route[:,0],route[:,2])
cfg['lighthouse_spur_xyz']=route.round(4).tolist()
cfg['lighthouse_approach']=[-63,4.5,317]
cfg['build_pads']['A04']['center']=[-66,4.5,322]
for key,p in [('ShrineSteps',climb),('LanternBeach',branch),('ShrineDescent',stairs)]:
    v=resample(p)
    v[:,1]=height(v[:,0],v[:,2])
    cfg['trails'][key]=v.round(4).tolist()
    cfg['road_widths_m'][key]=2.1
# March just the replacement cape from the very same elevation lattice.
from collections import defaultdict
edges=defaultdict(list)
for i,j in zip(*np.where(np.isfinite(post[:-1,:-1]))):
    vals=[post[i,j],post[i+1,j],post[i+1,j+1],post[i,j+1]]
    if min(vals)>=0 or max(vals)<0:continue
    corners=[(XS[i],ZS[j]),(XS[i+1],ZS[j]),(XS[i+1],ZS[j+1]),(XS[i],ZS[j+1])]
    cut=[]
    for k in range(4):
        m=(k+1)%4
        if (vals[k]>=0)==(vals[m]>=0):continue
        t=float(vals[k])/(float(vals[k])-float(vals[m]))
        cut.append(tuple(round(float(lerp(a,b,t)),4) for a,b in zip(corners[k],corners[m])))
    for a,b in zip(cut[::2],cut[1::2]):
        if a!=b:edges[a].append(b);edges[b].append(a)
p=min(edges)
shoreline=[p]
for _ in range(len(edges)+3):
    nxt=[v for v in edges[p] if len(shoreline)==1 or v!=shoreline[-2]]
    if not nxt:break
    p=nxt[0];shoreline.append(p)
    if p==shoreline[0]:break
print(shoreline[:2],shoreline[-2:],[(k,v) for k,v in edges.items() if len(v)!=2][:3])
assert len(shoreline)>1700 and shoreline[-1]==shoreline[0],len(shoreline)
cfg['shore_curve_xz_y_near_minus_0p82']=shoreline
save('terrain_contract',cfg)
save('cape',dict(gate=gate.tolist(),axis=f.tolist(),light=light.tolist(),cliff=cliff.tolist(),court=pos(0,-3)))
for name,keys in [('groves',['trees','rocks']),('foothills',['copses','banks'])]:
    data=read(name)
    for key in keys:
        rows=[]
        for row in data[key]:
            a,_,c,h=row[:4]
            if c<174 or a<-145:rows.append(row);continue
            lev=float(height(a,c))
            if not np.isfinite(lev) or lev<.28:continue
            lateral=(a+102)*r[0]+(c-210)*r[1];along=(a+102)*f[0]+(c-210)*f[1]
            if abs(lateral)<11 and -17<along<8:continue
            if min(np.hypot(road[:,0]-a,road[:,2]-c))<4.3 or min(math.hypot(t[0]-a,t[2]-c) for t in cfg['trails']['ShrineSteps'])<3.4:continue
            if c>285 and a>-76:continue
            if 187<c<244 and a>np.interp(c,cliff[:,2],cliff[:,0])-6.2:continue
            if sd.shape and min(math.hypot(t[0]-a,t[2]-c) for t in cfg['trails']['ShrineDescent'])<3.4:continue
            if 0<along<118 and abs(lateral)<4.8+.045*along:
                h=min(h,34.3-.26*along-lev)
                if h<1:continue
                row[3]=round(h,3)
            row[1]=round(lev,3)
            rows.append(row)
        data[key]=rows
    if name=="groves":
        rng=np.random.default_rng(720)
        for i in range(1200):
            a,c=rng.uniform(-124,-40),rng.uniform(202,331)
            lev=float(height(a,c))
            if not np.isfinite(lev) or lev<1.85:continue
            lateral=(a+102)*r[0]+(c-210)*r[1];along=(a+102)*f[0]+(c-210)*f[1]
            if abs(lateral)<10 and -14<along<6:continue
            if c>311 and a>-77:continue
            if 285<c<314 and a>-76:continue
            if 187<c<244 and a>np.interp(c,cliff[:,2],cliff[:,0])-6.2:continue
            if 208<c<240 and abs(lateral)<7:continue
            dist=min(np.hypot(road[:,0]-a,road[:,2]-c))
            if dist<3.3 or min(math.hypot(t[0]-a,t[2]-c) for t in cfg['trails']['ShrineSteps'])<2.4:continue
            if 0<along<55 and abs(lateral)<2.35:continue
            if min(math.hypot(t[0]-a,t[2]-c) for t in cfg['trails']['ShrineDescent'])<2.75:continue
            h=rng.uniform(3,8.9)
            if dist<4.6:h*=.5
            # Individual broad crowns can occupy 64% of tree height horizontally.
            h=min(h,(dist-1.58)/.64)
            if 242<c<268:
                h=min(h,(min(math.hypot(t[0]-a,t[2]-c) for t in cfg['trails']['ShrineDescent'])-1.03)/.64)
            if 0<along<117 and abs(lateral)<4.6+.04*along:h=min(h,34.1-.26*along-lev)
            if h>1.1:data['trees'].append([round(a,3),round(lev,3),round(c,3),round(h,3)])
    if name=="groves":
        # Short wind-shaped verge on the high side of the approach.
        for a,c in [(-60,305),(-59,303),(-61,308),(-63,304),(-62,311),(-67,307),(-71,305),(-58,308),(-60,301),(-66,301),(-72,312),(-73,306),(-62,291),(-68,288),(-70,285)]:
            lev=float(height(a,c))
            if min(np.hypot(road[:,0]-a,road[:,2]-c))>2.5:
                data["trees"].append([a,lev,c,2.25 if a>-63 else 4.7])
    if name=='foothills':
        # Sunlit layered shrubs at the inside of the last curve and beneath the
        # torii. Their casts are kept to the verges of the walking routes.
        rng=np.random.default_rng(742)
        for a,c in [(-55.4,305),(-55.5,306.8),(-56,307.4),(-58,308),(-59.4,309.4),(-61,310),(-62,311.8),(-62.6,313),(-63.7,312),(-63.9,314),(-64.5,312.6),(-60.7,309.5),(-62,307.7),(-60,306.6),(-56.3,304),(-57.7,302.7)]:
            h=min(rng.uniform(.8,1.68),(min(np.hypot(road[:,0]-a,road[:,2]-c))-1.60)/1.15)
            if h>.35:data['copses'].append([a,round(float(height(a,c)),3),c,round(h,3),round(rng.uniform(0,math.tau),2),.9])
        for side in [-1,1]:
            for i in range(50):
                lat=side*rng.uniform(3.6,10)
                along=rng.uniform(2,23)
                a,_,c=pos(lat,along)
                h=min((abs(lat)-1.32)/1.27,rng.uniform(.77,2.7))
                data['copses'].append([round(a,3),round(float(height(a,c)),3),round(c,3),round(h,3),round(rng.uniform(0,math.tau),2),.89])
    if name=='groves':
        # Weathered gravel and exposed boulders break the hard sand/stone
        # boundary. Keep the sandy landing and sight line free.
        rng=np.random.default_rng(552)
        for zc in [*np.arange(317.8,331,.9),*np.arange(188,242,1.45),*np.arange(272,286,1.21)]:
            if zc<242:
                a=np.interp(zc,cliff[:,2],cliff[:,0])+rng.uniform(4.9,6.7)
            elif zc<286:a=-49.4+rng.uniform(-2.4,.64)
            else:a=-56.1+rng.uniform(-.85,.41)
            lev=float(height(a,zc))
            radius=rng.uniform(.42,1.35)
            if np.isfinite(lev) and -.9<lev<3.7:
                data['rocks'].append([round(float(a),3),round(lev,3),round(float(zc),3),round(radius,3)])
    save(name,data)
print('tower',height(-66,322),'shrine',height(-102,210),'shoreline',len(shoreline))
