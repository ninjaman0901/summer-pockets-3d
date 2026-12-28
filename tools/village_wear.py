"""G: bake continuous village wear, stoops, and woodland access onto the
physical soil. Coordinates and small bends are design, not anime measurements.
The old ring survey is retained as a regression fixture, not as the renderer.
"""
from pathlib import Path
import json
import numpy as np
from ground_sampler import GLB,grid,sample_field,XS,ZS
root=Path(__file__).resolve().parents[1]
A=root/'assets/village'
get=lambda k:json.loads((A/(k+'.json')).read_text())
src=get('terrain_contract')
bed=grid(GLB(A/'ground.glb').read('IslandGround-col'))
ring=np.array(src['ring_centerline_xyz'])
field=np.zeros((501,1501,4),np.float64)
origin=np.array([-323.,48.])
def lift(pts):
    x,z=np.array(pts).T
    return np.c_[x,sample_field(bed,XS,ZS,x,z),z]
def smooth(a,b,v):
    t=np.clip((v-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def imprint(a,b,r0,r1,channel,soft=.29):
    a,b=np.array(a),np.array(b)
    pad=1+max(r0,r1)+soft
    x0,z0=np.maximum([0,0],np.floor((np.minimum(a,b)-origin-pad)*5).astype(int))
    x1,z1=np.minimum([field.shape[1],field.shape[0]],np.ceil((np.maximum(a,b)-origin+pad)*5).astype(int))
    if z1<=z0 or x1<=x0:return
    x=np.arange(x0,x1)[None,:]*.2+origin[0]
    z=np.arange(z0,z1)[:,None]*.2+origin[1]
    ax,az=a;dx,dz=b-a
    t=np.clip(((x-ax)*dx+(z-az)*dz)/max(1.e-6,dx*dx+dz*dz),0.,1.)
    d=np.hypot(x-ax-t*dx,z-az-t*dz)
    w=np.maximum(r0+t*(r1-r0),.025)
    v=1.-smooth(-soft,soft,d-w)
    field[z0:z1,x0:x1,channel]=np.maximum(field[z0:z1,x0:x1,channel],v)
def stroke(q,widths,c,e):
    ws=np.broadcast_to(np.asarray(widths),(len(q),))
    for a,b,u,v in zip(q,q[1:],ws,ws[1:]):imprint(a,b,u,v,c,e)
def spline(xx,yy,query):
    idx=np.clip(np.searchsorted(xx,query)-1,0,len(xx)-2)
    m=np.gradient(yy,xx)
    a=xx[idx];b=xx[idx+1];u=np.clip((query-a)/(b-a),0,1)
    return yy[idx]*(1-3*u*u+2*u**3)+yy[idx+1]*(3*u*u-2*u**3)+(u-u*u*2+u**3)*m[idx]*(b-a)+(-u*u+u**3)*m[idx+1]*(b-a)
# Centreline via the two fixed forest entries, three side turns and the
# gates, not an arbitrary sine wave. Pass to one side of each frontage group.
s,d=96,411
rx=ring[s:d+1,0][::-1]
old=ring[s:d+1,2][::-1]
land=np.array([[-308,70.,1.77],[-301.,70.04,1.43],[-293.,71.12,1.29],[-285.,71.92,1.34],[-277.,70.,1.59],[-268.,70.45,1.04],[-258.,71.8,1.37],[-245.,71.42,1.28],[-237.,70.65,1.43],[-233.,70.,1.58],[-222.,69.16,1.15],[-208.,69.96,1.35],[-197.,70.41,1.34],[-188.,71.62,1.13],[-179.,72.38,.98],[-165.,71.06,1.05],[-157.,69.56,1.13],[-150.,69.,1.57],[-143.,68.89,1.24],[-130.,69.57,1.29],[-116.,70.71,1.15],[-106.,72.,1.45],[-95.,72.32,.96],[-83.,69.47,1.19],[-74.,68.48,1.29],[-65.,69.38,1.11],[-56.,70.47,1.32],[-49.,71.47,1.27],[-40.,70.78,1.61],[-31.,70.8,1.77]])
weight=smooth(-306.,-300.,rx)*(1-smooth(-40.,-34.,rx))
cz=old+(spline(land[:,0],land[:,1],rx)-old)*weight
wr=1.76+(spline(land[:,0],land[:,2],rx)-1.76)*weight
P=np.c_[rx,cz]
road=lift(P)
stroke(P,wr,0,.26)
stroke(P,10.5,3,5.)
doors=[]
for i,b in enumerate(get('hamlets')):
    if not (28<=i<=47 or 67<=i<=73):continue
    x,y,z=b['p']
    if 'approach' in b:
        # Door axes and their pots rotate with the original instance. Paired
        # side doors can branch from the same mouth. Keep all 27 walk legs.
        ax=np.deg2rad(b['yaw'])
        east=np.array([np.cos(ax),-np.sin(ax)])
        front=np.array([np.sin(ax),np.cos(ax)])
        pt=np.array([x,z])-1.39*east+2.71*front
        tmp=np.array(b['approach'],float)
        j0=int(np.argmin(abs(rx-tmp[0,0])))
        assert np.linalg.norm(P[j0]-tmp[0])<.001 and np.linalg.norm(pt-tmp[-1])<.001
        tmp[0]=P[j0];tmp[-1]=pt
        porch=lift(tmp)
        doors.append([j0,'Hm%02d'%i,porch])
        shared=i in (38,39,67,68,72,73) and len(tmp)>=4
        radii=np.linspace(.49+.025*(i%3),.47,num=len(tmp))
        if shared:radii[:4]=[.735,.627,.659,.713]
        radii[-2:]=[.532,.589]
        stroke(tmp,radii,1,.29)
        if i in (67,68,72,73):stroke(tmp,1.45,3,1.05)
        # Depressed earth apron only between the threshold posts.
        a=pt-.16*front
        imprint(a-.66*east,a+1.09*east,.46,.51,1,.23)
        assert abs(porch[-1,1]-y)<.09
        continue
    side=1.-b['yaw']/90.
    x-=1.364*side
    z+=2.541*side
    shift=[1.15,-.86,1.83,.39,-1.56,.79,-.42,-1.64][i%8]
    # Last metre is always directly in front of the actual door opening.
    j0=int(np.argmin(abs(rx-(x+shift))))
    ox,oz=P[j0]
    tmp=[[ox,oz],[.88*ox+.12*x,.72*oz+.28*z],[.17*ox+.83*x,.33*oz+.67*z],[x,z+.84*side],[x,z]]
    porch=lift(tmp)
    doors.append([j0,'Hm%02d'%i,porch])
    apron=.53+.05*((i*7)%5)
    stroke(tmp,[.76*apron,.83*apron,.64,.745,.75],1,.31)
    imprint([x-.98,z-.16*side],[x+1.62,z-.16*side],.59,.61,1,.26)
    assert abs(porch[-1,1]-y)<.09
assert len(doors)==27
doors.sort(key=lambda r:r[0])
# Office threshold is retained. Physical collision stops the player before the door.
office_x=-40.
j0=np.argmin(abs(rx-office_x))
entry=lift([P[j0],[-40.23,72.92],[-40.,74.95]])
stroke(entry[:,::2],[1.47,1.11,1.18],1,.32)
# Forest pass originates at both older junctions. River and settlement routes
# retain their own grade and textures where they meet this block.
fp=np.array(src['trails']['ForestPass'])
w=.778+.079*np.sin(fp[:,0]*.31)+.11*np.sin(fp[:,2]*.443)
for j in [0,96,162,len(fp)-1]:
    w+=.528*(1-smooth(0.,4.7,np.abs(np.arange(len(fp))-j)))
stroke(fp[:,::2],w,2,.42)
stroke(fp[:,::2],8.5,3,6.5)
for name in ('SchoolLane','SchoolRoad','ValleyRoad'):
    q=np.array(src['trails'][name][:4])[:,::2]
    stroke(q,[1.28,1.08,.85,.55],2,.24)
# Bind shared soil all around the railway clearing and the cave mouth; no
# resurfacing the interior tunnel, ship, shore, or the separate cape grove.
kc=get('kamome_route_waypoints')
for tr in [kc['walk_waypoints'][:42],kc['siding'],kc['store_siding'],kc['forest_curve']]:
    stroke(np.array(tr)[:,::2],5.33,3,4.15)
q=lift(fp[:,::2]);assert np.isfinite(q).all();assert np.max(abs(np.diff(q[:,1])))<.4
print('stale vertical fixture, not a floating surface',sum(abs(q[:,1]-fp[:,1])>.16),'trimmed to the actual soil')
new=ring.copy();new[s:d+1]=road[::-1]
def simple(v):return np.round(v,4).tolist()
def record(label,p):return [label,simple(p)]
segments=[]
current=0
for mark,label,points in doors:
    if mark>current:segments.append(record('village to '+label,road[current:mark+1]))
    segments.append(record(label+' door',points))
    segments.append(record(label+' street',points[::-1]))
    current=mark
if j0>current:segments.append(record('approach to office',road[current:j0+1]))
segments.append(record('office forecourt',entry));segments.append(record('office return',entry[::-1]))
segments.append(record('onward to old coastal fork',road[j0:]))
segments.append(record('back via the lived-in street',road[::-1]))
meta={'description':'27 frontages and office access. Authored within existing plotted ground. Not an assertion of exact canon geography.', 's':s,'d':d,'forest':simple(q),'lane':simple(road),'control_xzr':land.tolist(),'width_range_m':np.round([min(wr)*2,max(wr)*2],3).tolist(),'max_lateral_shift':float(np.max(abs(cz-old))),'metres':float(np.linalg.norm(np.diff(road,axis=0),axis=1).sum()),'door_legs':segments}
(A/'woodlane.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':'))+'\n')
(root/'lighting/woodlane.dat').write_bytes(np.rint(np.clip(field,0.,1.)*255).astype(np.uint8).tobytes())
print('Door connections',len(doors),'length',round(meta['metres'],2),'max lateral adjustment',round(meta['max_lateral_shift'],2),'new width range',meta['width_range_m'])
print('West, east',road[0].round(3),road[-1].round(3),'office',entry[-1].round(3))
print('Turn in',[(r[1],int(r[0])) for r in doors[:4]])

# A second field, confined to the outside of the portal. The track, forks
# and foreground glades share the mask even where the surface owner changes.
field=np.zeros((301,601,4),np.float64)
origin=np.array([-324.,104.])
for tr in [kc['walk_waypoints'][14:39],kc['siding'],kc['store_siding'],kc['forest_curve']]:
    q=np.array(tr)[:,::2]
    stroke(q,1.095,0,.70)
    stroke(q,4.80,2,4.15)
    stroke(q,1.70,3,.86)
# Tread continues independently from the steel rails; the tent fronts are
# set into soil right of the opening. No rails go into the cave.
q=np.array(kc['walk_waypoints'][38:42])[:,::2]
stroke(q,[1.55,1.43,1.24,1.66],1,.72)
stroke(q,6.37,2,4.5)
stroke(q,2.65,3,1.46)
q=[[-311.26,130.14],[-313.85,130.46],[-315.14,132.21],[-316.87,132.06],[-317.52,131.97]]
stroke(q,[1.42,1.68,1.16,1.28,.65],1,.82)
stroke(q,2.56,3,.91)
stroke(q,6.53,2,2.97)
stroke(fp[120:181,::2],w[120:181],1,.42)
# H: the entrance is merely grass and broken stone at first. No ballast strip.
q=np.array(kc['walk_waypoints'][:15])[:,::2]
stroke(q,[.37,.43,.64,.73,.54,.67,.73,.57,.53,.81,.60,.59,.74,.79,.94],1,.54)
stroke(q,4.51,2,3.93)
stroke(q,1.45,3,.94)
near=np.array(kc['walk_waypoints'][0])
stroke([[fp[162,0],fp[162,2]],near[::2]],[.33,.38],1,.51)
stroke([[-222.95,150.95],[-224.01,151.42],[-225.24,151.69],[-226.08,151.74]],[.84,1.13,1.49,1.6],1,.79)
(root/'lighting/rail_glade.dat').write_bytes(np.rint(np.clip(field,0,1)*255).astype(np.uint8).tobytes())

