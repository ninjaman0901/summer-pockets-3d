"""Read-back of indexed triangles only. No Godot import or physics invocation.
Area in XZ square metres. Keep path wear separate from natural traversability.
"""
from __future__ import annotations
import math,json
from collections import defaultdict
import numpy as np
from west_headland_i import GROUND,CURVE,load_json,write_json,zero_trace
SEA=0.; MAX_ANGLE=32.
W108=(-373.752,112.536)
SADDLE=(-374.5,141.8)
HIGH=(-387.6,176.35)
ROCK=(-389.4,214.15)
WEST=(-401.9,166.7)
EAST=(-357.5,185.6)
def marks(w):
    # XZ design stations, not paths lifted off the ground. Main route goes
    # north-south. Both shore returns work independently. Cross exposed stone
    # to woods over the off-centre high point rather than tracing a closed ring.
    return {'orchard_ridge':[
     W108,(-372.31,113.34),(-371.42,114.83),(-372.05,119.75),(-373.04,124.8),(-374.46,129.5),
     (-374.18,133.4),(-373.6,137.8),SADDLE,(-377.8,145.86),(-378.56,149.24),
     (-381.97,151.35),(-384.35,153.87),(-382.24,156.57),(-379.18,159.88),
     (-378.57,163.8),(-380.97,166.81),(-384.55,170.67),HIGH,
     (-389.12,181.47),(-387.60,186.45),(-383.70,191.78),(-381.82,196.36),
     (-382.66,200.35),(-386.51,204.33),(-389.18,207.57),(-390.10,210.96),ROCK],
    'west_return':[
     ROCK,(-392.14,209.26),(-395.69,204.85),(-398.15,201.8),(-397.17,197.50),
     (-399.36,193.50),(-401.56,188.54),(-401.41,183.87),(-400.56,180.16),
     (-402.51,175.86),(-405.11,171.46),(-404.60,168.51),WEST,
     (-400.97,162.01),(-398.61,158.32),(-394.25,156.31),(-390.77,153.91),
     (-387.74,149.85),(-384.00,146.26),(-380.62,144.04),(-377.34,143.80),SADDLE],
    'east_return':[
     ROCK,(-385.11,212.6),(-381.47,209.19),(-378.58,207.49),(-374.82,206.32),
     (-370.48,206.80),(-366.44,206.16),(-364.70,201.95),(-364.69,198.42),
     (-361.75,194.60),(-358.76,190.78),EAST,(-359.55,182.16),(-360.25,178.69),
     (-358.61,174.54),(-359.04,170.95),(-361.22,167.26),(-362.79,163.14),
     (-365.92,158.52),(-367.40,153.29),(-367.88,148.33),(-366.93,143.53),
     (-365.61,139.13),(-364.79,135.41),(-365.86,131.80),(-365.43,127.38),
     (-363.92,122.32),tuple(w[95,::2])],
    'high_crossing':[
     WEST,(-398.53,169.32),(-395.96,172.95),(-391.68,174.28),HIGH,
     (-384.16,178.56),(-382.18,181.69),(-378.26,183.57),(-375.06,186.89),
     (-370.83,188.63),(-365.66,188.50),(-361.34,186.03),EAST]}
def interp(anchors,step=.39):
    q=np.asarray(anchors,float)
    q=np.vstack([2*q[0]-q[1],q,2*q[-1]-q[-2]])
    pieces=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        s=np.linspace(0.,1.,int(np.ceil(np.linalg.norm(c-b)/step*1.25)),endpoint=False)[:,None]
        pieces.append(b+.5*s*((c-a)+s*(2*a-5*b+4*c-d+s*(-a+3*b-3*c+d))))
    return np.vstack([*pieces,q[-2]])
def refine(q,step=.075):
    parts=[]
    for a,b in zip(q,q[1:]):
        parts.append(np.linspace(a,b,int(np.ceil(np.linalg.norm(a-b)/step)),endpoint=False))
    return np.vstack([*parts,q[-1]])
def cast(q,g,gs):
    return gs.sample_field(g,gs.XS,gs.ZS,q[:,0],q[:,1])
def lay(q,g,gs):
    return np.c_[q[:,0],cast(q,g,gs),q[:,1]]
def normal(t):return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
def angle(t):
    n=normal(t)
    return np.rad2deg(np.arctan2(np.linalg.norm(n[:,::2],axis=1),n[:,1]))
def dry(t,level=0.):
    # Clip each planar triangular facet at water, not at its centroid.
    lo,mid,hi=np.sort(t[:,:,1]-level,axis=1).T
    a=(lo>=0.).astype(float);j=(lo<0.)&(mid>=0.);k=(mid<0.)&(hi>=0.)
    a[j]=1.-lo[j]**2/((mid[j]-lo[j])*(hi[j]-lo[j]))
    a[k]=hi[k]**2/((hi[k]-lo[k])*(hi[k]-mid[k]))
    return .5*np.abs(normal(t)[:,1])*a
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def inside(q,tri):
    a=tri;b=np.roll(tri,-1,axis=-2)
    z=cross(b-a,q[...,None,:]-a)
    return (z.max(-1)<=1.e-8)|(z.min(-1)>=-1.e-8)
def flood(p,f,lev=SEA,strict=False):
    # Count flood connectivity only through shared dry edge intervals, not
    # through corner points. Restrict it to the immediate vicinity of W108.
    t=p[f];xyz=t[:,:,::2]
    ok=(angle(t)<MAX_ANGLE)&((t[:,:,1].min(1) if strict else t[:,:,1].max(1))>lev)
    start=np.flatnonzero(inside(np.array(W108),xyz)&ok)
    assert len(start)
    graph=defaultdict(list)
    for j in np.flatnonzero(ok):
        a,b,c=map(int,f[j])
        for a0,b0 in ((a,b),(b,c),(a,c)):
            if max(p[a0,1],p[b0,1])>lev:graph[tuple(sorted([a0,b0]))].append(j)
    seen=np.zeros(len(t),bool)
    visit=list(start)
    while visit:
        i=visit.pop()
        if seen[i]:continue
        seen[i]=True
        a,b,c=map(int,f[i])
        for a0,b0 in ((a,b),(b,c),(a,c)):
            for j in graph.get(tuple(sorted([a0,b0])),[]):
                if not seen[j]:visit.append(j)
    return seen
def point_line(q,a,b):
    d=b-a;frac=(((q-a)*d).sum(-1)/np.maximum((d*d).sum(-1),1.e-24)).clip(0,1)
    return np.linalg.norm(q-(a+d*frac[...,None]),axis=-1)
def triangle_dist(poly,tris,ceiling=20.):
    # Closest continuous XZ distance between a polyline and EVERY triangle.
    # A whole bad triangle is excluded even when only one vertex is wet.
    # Centerline-hull intersections and segment endings inside are distance 0.
    out=np.full(len(tris),ceiling)
    for a,b in zip(poly,poly[1:]):
        center=.5*(a+b)
        mid=tris.mean(1)
        ix=np.flatnonzero(((mid-center)**2).sum(1)<(np.minimum(out,ceiling)+np.linalg.norm(b-a)*.5+3.01)**2)
        if not len(ix):continue
        v=tris[ix];w=np.roll(v,-1,axis=1)
        den=cross(b-a,w-v)
        n0=cross(v-a,w-v);n1=cross(v-a,b-a)
        yes=((den>0)&(n0>=0)&(n0<=den)&(n1>=0)&(n1<=den))|((den<0)&(n0<=0)&(n0>=den)&(n1<=0)&(n1>=den))
        hit=yes.any(1)|inside(a,v)|inside(b,v)
        d=np.minimum.reduce([point_line(v,a,b),point_line(a,v,w),point_line(b,v,w)]).min(1)
        out[ix]=np.minimum(out[ix],np.where(hit,0.,d))
    return out
def distance_path(q,r):
    return point_line(q[:,None],r[None,:-1],r[None,1:]).min(1)
def slopes_and_lengths(xyz):
    d=np.diff(xyz,axis=0)
    along=np.linalg.norm(d[:,::2],axis=1)
    return dict(length_xz_m=round(float(along.sum()),3),
        length_surface_m=round(float(np.linalg.norm(d,axis=1).sum()),3),
        min_y=round(float(xyz[:,1].min()),3),max_y=round(float(xyz[:,1].max()),3),
        max_pitch_deg=round(float(np.rad2deg(np.arctan2(np.abs(d[:,1]),along)).max()),3))
def trace_height(q,tris,base):
    out=base.copy()
    for t in tris:
        u,v,w=t[:,::2];d=cross(v-u,w-u)
        if abs(d)<1e-9:continue
        ij=np.flatnonzero(np.all((q>=t[:,::2].min(0)-.000001)&(q<=t[:,::2].max(0)+.000001),axis=1))
        if not len(ij):continue
        du=cross(q[ij]-u,w-u)/d;dv=cross(v-u,q[ij]-u)/d
        use=(du>=-1e-6)&(dv>=-1e-6)&(du+dv<=1.000001)
        y=t[0,1]+du*(t[1,1]-t[0,1])+dv*(t[2,1]-t[0,1])
        out[ij[use]]=np.fmax(y[use],out[ij[use]])
    return out
def wall_and_sea(gs,paths,terrain,original):
    # Retained wharf/fork/old steps. Use only indexed surfaces. The dormant
    # vertex arrays still contain retired C136..450 positions in some H builds.
    wall=gs.GLB(paths['wall']);segments={};height=[];rails=[]
    for k in wall.meshes:
        e=wall.read(k,'indices');v=wall.read(k)[e].astype(float)
        bbox=(v[:,:,0].min(1)<-355)&(v[:,:,0].max(1)>-431)&(v[:,:,2].max(1)>108)&(v[:,:,2].min(1)<229)
        v=v[bbox]
        if not len(v):continue
        segments[k]=[len(v),round(float(v[:,:,2].max()),4)]
        if k.endswith('-col'):height.append(v)
        if 'Rail' in k:rails.append(v)
    assert segments and max(s[1] for s in segments.values())<134.,'The previous seawall has not been retired in this input'
    coast=load_json(paths['coast'])
    loop={a['key']:np.asarray(a['points'],float)for a in coast['loop']}
    west=loop['naruse_orchard']
    assert np.linalg.norm(west[-1,::2]-W108)<.01 and np.linalg.norm(west[0]-[-308.,4.2,70.])<.1
    for k,l in [('courtyard_west','naruse_orchard'),('naruse_orchard','orchards'),('orchards','homecoast')]:
        assert np.linalg.norm(loop[k][-1,::2]-loop[l][0,::2])<.02
    # West-facing normal at the terrace, then around the bend. At each stop
    # inspect the retained open-water fan, not just the two central rays.
    shore=loop['homecoast']
    c=np.argmin(np.linalg.norm(shore[:,::2]-[-391.9851,128.6994],axis=1))
    fan={}
    for j in (c,c+9,c+20,c+36):
        d=shore[j+3,::2]-shore[j,::2];n=np.array([d[1],-d[0]])/np.linalg.norm(d)
        o=shore[j,::2];az=np.arctan2(n[1],n[0])+np.deg2rad(np.arange(-12,13))
        line=o+np.arange(4.,96.251,.25)[None,:,None]*np.c_[np.cos(az),np.sin(az)][:,None,:]
        wet=[]
        for grd in [original,terrain]:
            y=cast(line.reshape(-1,2),grd,gs).reshape(line.shape[:2])
            wet.append((~np.isfinite(y))|(y<0.))
        fan['C452+'+str(j-c)]={'pos':shore[j].tolist(),'normal_xz':n.round(5).tolist(),
          'clear_old':int(wet[0].all(1).sum()),'clear_new':int(wet[1].all(1).sum()),
          'central_clear_from_4m':bool(wet[1][12].all()),'clear_left_center_right':wet[1][[0,12,24]].all(1).tolist()}
    q0=shore[c,::2]
    cut=interp([q0,(-390.71,129.93),(-390.13,131.27),(-389.72,132.54),(-388.89,133.72),(-388.65,134.93),(-389.07,135.66)],.12)
    q=refine(cut,.024)
    hh=trace_height(q,np.vstack(height),cast(q,terrain,gs))
    raw=lay(q,terrain,gs)
    trace=np.c_[q[:,0],hh,q[:,1]]
    m=slopes_and_lengths(trace);m.update(max_sample_gap_m=round(float(abs(np.diff(hh)).max()),4),
        min_rail_distance_m=round(float(distance_path(np.vstack(rails)[:,:,::2].reshape(-1,2),q).min()),3),
        unchanged_ground=bool(np.array_equal(cast(q,original,gs),raw[:,1])))
    ray=trace[-1,::2]+np.arange(.01,4.01,.01)[:,None]*np.array([-.79,.613106])
    y=cast(ray,terrain,gs);hit=np.flatnonzero(y<=0.)
    m['water_dropoff_xz_m']=round(float(np.linalg.norm(ray[hit[0]]-trace[-1,::2])),3) if len(hit) else None
    # A second path backs up along the existing orchard grade, clears the
    # old lip to the side and rounds down to the same tidal notch.
    orchard=loop['orchards']
    j=int(np.argmin(np.linalg.norm(orchard[:,::2]-[-386.536,125.569],axis=1)))
    roots=np.vstack([q0,orchard[j:][::-1,::2]])
    if np.linalg.norm(roots[0]-roots[1])<.001:roots=roots[1:]
    q2=interp([*roots,(-385.23,127.12),(-384.91,129.68),(-385.83,132.11),
        (-387.35,134.27),(-389.07,135.66)],.020)
    h2=trace_height(q2,np.vstack(height),cast(q2,terrain,gs))
    xyz2=np.c_[q2[:,0],h2,q2[:,1]];beach=slopes_and_lengths(xyz2)
    beach.update(unchanged_ground=bool(np.array_equal(cast(q2,original,gs),cast(q2,terrain,gs))),
       max_sample_gap_m=round(float(abs(np.diff(h2)).max()),4),
       max_pitch_10cm_deg=slopes_and_lengths(xyz2[::6])['max_pitch_deg'])
    # A 1 cm discontinuity at the inherited junction is separately reported,
    # never hidden as a nominal grade or counted as new terrain.
    print('C452 cuts',beach,m, np.max(np.abs(cast(q2,original,gs)-cast(q2,terrain,gs))))
    assert beach['unchanged_ground'] and m['unchanged_ground'] and beach['max_sample_gap_m']<.045
    assert all(row['clear_old']==row['clear_new']==25 for row in fan.values())
    def pack(xyz,step):
        return np.vstack([xyz[:-1:step],xyz[-1]]).round(5).tolist()
    return {'C452_gentle_shore':beach,'indexed_wall_max_z':max(s[1] for s in segments.values()),'lookouts':fan,'C452_stone_to_beach':m,
         'unchanged_walk_to_W108_from':west[0].tolist(),'unchanged_walk_from_west_forest':loop['courtyard_west'][0].tolist()},{'gentle':pack(xyz2,6),'short':pack(trace,4)},west,np.vstack(height)
def check(gs,h,paths,out,build):
    old=gs.GLB(paths['ground']);new=gs.GLB(out/'ground.glb')
    p=old.read(GROUND).astype(float);f=old.read(GROUND,'indices')
    q=new.read(GROUND).astype(float);u=new.read(GROUND,'indices')
    assert old.meshes==new.meshes and old.doc['nodes']==new.doc['nodes']
    assert np.array_equal(f,u[:len(f)]) and np.array_equal(p[:,::2],q[:len(p),::2])
    assert np.all(q[:len(p),1]>=p[:,1]) and np.isfinite(q).all()
    assert len(np.unique(q[:,::2],axis=0))==len(q)
    unchanged_views=0
    changed=set([*new.meshes[GROUND]['attributes'].values(),new.meshes[GROUND]['indices']])
    for i in range(len(new.doc['accessors'])):
        if i not in changed:
            assert np.array_equal(old.access(i),new.access(i))
            unchanged_views+=1
    delta=(p[:,1]!=q[:len(p),1]);impact=np.r_[q[:len(p)][delta],q[len(p):]]
    assert impact[:,0].max()<=-346 and impact[:,2].min()>134.
    for attr in ('NORMAL','COLOR_0'):
        arr=new.read(GROUND,attr);ok=(p[:,0]>=-343.37)|(p[:,2]<=132.)|(p[:,0]<-440.)
        assert np.array_equal(old.read(GROUND,attr)[ok],arr[:len(p)][ok])
    # Catch a split lip, orphan surface, inverted triangle or nonmanifold edge.
    assert np.all(u[len(f):].reshape(-1,6).max(1)>=len(p))
    assert np.array_equal(np.unique(u[len(f):][u[len(f):]>=len(p)]),np.arange(len(p),len(q)))
    here=(q[:,0]>=-436)&(q[:,0]<=-340)&(q[:,2]>=106)&(q[:,2]<=239)
    local=np.flatnonzero(here[u].all(1));edges=u[local]
    t=q[edges];grade=angle(t);assert np.all(normal(t)[:,1]==4.)
    assert len(np.unique(np.sort(edges,axis=1),axis=0))==len(edges)
    aa=np.r_[edges[:,[0,1]],edges[:,[1,2]],edges[:,[2,0]]]
    boundary,count=np.unique(np.sort(aa,axis=1),axis=0,return_counts=True)
    assert count.max()==2
    sea=q[boundary[(count==1)&(boundary.max(1)>=len(p))]]
    assert sea[:,:,1].max()<0.,'Exposed outer seam'
    before=gs.grid(p);after=gs.grid(q)
    net=dry(t); prior=local<len(f); net[prior]-=dry(p[edges[prior]])
    assert (net>=-1.e-7).all()
    wet=flood(q,edges,0.); conservative=flood(q,edges,.25,strict=True)
    area=float(net.sum());connected=float(net[wet].sum());safe=float(net[conservative].sum())
    assert area>3850. and connected>3000. and safe>2900.
    focus=impact[impact[:,1].argmax()]
    plant=np.array(load_json(h/'assets/village/groves.json')['trees'])
    plant=plant[(plant[:,0]>-428)&(plant[:,0]<-343)&(plant[:,2]>99)&(plant[:,2]<229)]
    assert np.array_equal(cast(plant[:,::2],before,gs),cast(plant[:,::2],after,gs))
    strip=zero_trace(q,u)
    # Conservative channel: the entire cave's solid hull remains east of
    # this X bound (underwater facets included), not just its nearest dry face.
    kc=gs.GLB(h/'assets/village/KamomeCove.glb')
    rock='KamomeSolids-colonly';cape=kc.read(rock)[kc.read(rock,'indices')]
    cove_x=float(cape[:,:,0].min())
    channel=strip[(strip[:,1]>159.)&(strip[:,1]<=224.5)]
    x1=float(channel[:,0].max())
    assert cove_x-x1>3.5 and impact[:,0].max()<cove_x
    sh=load_json(out/'terrain_contract.json');oldc=load_json(paths['contract'])
    new_curve=sh.pop(CURVE);ori_curve=oldc.pop(CURVE)
    assert sh==oldc and new_curve[0]==new_curve[-1]
    L=np.array(new_curve);v=L[(L[:,0]<-348.)&(L[:,0]>-425.)&(L[:,1]>122.56)&(L[:,1]<229.)]
    surferr=float(abs(cast(v,after,gs)).max())
    assert surferr<.001
    oldwalk,to_sea,w,cover=wall_and_sea(gs,paths,after,before)
    plans=marks(w)
    plans['qa_only_free_walk']=[W108,(-372.31,113.34),(-371.42,114.83),(-372.05,119.75),
       (-373.12,125.74),(-374.23,131.57),(-373.18,137.96),(-372.29,144.75),
       (-373.84,150.14),(-375.23,158.62),(-371.54,171.17),(-369.26,184.58),
       (-370.38,198.13),(-380.47,203.06),(-392.27,197.74),(-397.42,186.8),
       (-394.74,180.65),(-396.37,169.97),(-391.72,161.54),(-386.47,156.54),
       (-381.14,148.91),SADDLE]
    curves={};totals={}
    for name,pts in plans.items():
        a=interp(pts);xyz=lay(a,after,gs)
        r=refine(a)
        heights=lay(r,after,gs)
        report=slopes_and_lengths(heights)
        dr=triangle_dist(a,t[:,:,::2])
        assert np.isfinite(xyz).all()
        shortest=dr[~conservative].min()
        lmargin=float(np.min(distance_path(plant[:,::2],r)))
        report.update(terrain_clear_width_m=round(float(shortest*2.),3),
            nearest_legacy_root_m=round(lmargin,3),max_grade_1m_radius_deg=round(float(grade[dr<=1.].max()),3),
            max_grade_1_5m_radius_deg=round(float(grade[dr<=1.5].max()),3),
            max_surface_step_over_ground_m=round(float((trace_height(r,cover,heights[:,1])-heights[:,1]).max()),4))
        print('Route',name,report)
        assert shortest>=1.82 and lmargin>1.66 and report['max_grade_1_5m_radius_deg']<MAX_ANGLE
        assert report['max_surface_step_over_ground_m']<.01 and report['min_y']>1.6
        totals[name]=report
        curves[name]={'stations_xz':pts,'points':xyz.round(5).tolist(),'width':1.42 if name=='orchard_ridge' else 1.25}
    sidestep=curves.pop('qa_only_free_walk')
    # Reusable continuous XYZ fixtures: do not paint or lay decks along
    # these test cuts. Both returns share *real* endpoints, not nearby spawns.
    def close(a,b):
        return np.linalg.norm(a-b,axis=-1)
    def split(a,p):
        i=np.argmin(close(a[:,::2],p));assert close(a[i,::2],p)<.0001
        return a[:i+1],a[i:]
    def chain(*pieces):
        for a,b in zip(pieces,pieces[1:]):assert close(a[-1],b[0])<.001
        return np.vstack([pieces[0],*[a[1:] for a in pieces[1:]]])
    ridge,port,lee,trans=[np.array(curves[k]['points']) for k in ('orchard_ridge','west_return','east_return','high_crossing')]
    stem,_=split(ridge,SADDLE);_,bypass=split(port,WEST);_,lea=split(lee,EAST)
    home=lay(w[95:,::2],after,gs).round(5)
    loops={'west_loop':chain(ridge,port,stem[::-1]),'east_loop':chain(ridge,lee,home),
       'cross_loop':chain(stem,bypass[::-1],trans,lea,home),'free_loop':chain(np.array(sidestep['points']),stem[::-1])}
    loop_stats={}
    for k,r in loops.items():
        assert np.linalg.norm(r[0]-r[-1])<.001
        assert np.linalg.norm(np.diff(r[:,::2],axis=0),axis=1).max()<1.01
        loop_stats[k]=slopes_and_lengths(r)
    free=np.array(sidestep['points'])[:,::2]
    dist=np.minimum.reduce([distance_path(free,r[:,::2]) for r in [ridge,port,lee,trans,home]])
    loop_stats['free_loop'].update(away_from_any_proposed_wear_max_m=round(float(dist.max()),3),
       at_least_3m_off_lines_m=round(float(np.linalg.norm(np.diff(free,axis=0),axis=1)[np.minimum(dist[1:],dist[:-1])>3].sum()),3))
    write_json(out/'west_headland_qa.json',{k:r.tolist() for k,r in loops.items()})
    write_json(out/'west_headland_routes.json',dict(reference='Godot (east X, up Y, south Z), metres; native support, not a navmesh or animated-source dimensions.',
        routes=curves,west_road_return=home.tolist(),c452_beach=to_sea,
        points={key:lay(np.array([loc]),after,gs).round(5)[0].tolist() for key,loc in
         [('orchard',W108),('saddle',SADDLE),('high',HIGH),('south',ROCK),('west',WEST),('east',EAST)]}))
    ax=np.arange(-432,-336,2);az=np.arange(100,240,2)
    index=np.ix_(np.searchsorted(gs.XS,ax),np.searchsorted(gs.ZS,az))
    np.savez_compressed(out/'west_dem.npz',x=ax,z=az,before=before[index],after=after[index],
       high_resolution_xz=t[:,:,::2],tri_xyz=t,grade_deg=grade,connected_32=wet,full_dry_connected_32=conservative,net_dry_m2=net)
    return dict(build=build,criteria='Static indexed GLB triangle audit, XZ projected m². Not a Godot run.',
        untouched_non_ground_accessors=unchanged_views,unchanged_legacy_tree_seats=len(plant),max_y_open_boundary=round(float(sea[:,:,1].max()),4),
        atlas_max_residual_m=round(surferr,6),raised_or_added_xz_bounds=[impact[:,::2].min(0).tolist(),impact[:,::2].max(0).tolist()],
        dry_delta_m2=round(area,3),under_32_delta_m2=round(float(net[grade<32.].sum()),3),
        under_32_from_W108_delta_m2=round(connected,3),all_vertices_above_025_from_W108_delta_m2=round(safe,3),
        connected_percent=round(100.*connected/area,2),crest_xyz=focus.round(4).tolist(),
        channel=dict(cove_x_min=round(cove_x,4),eastmost_new_land_at_z159plus=round(x1,4),conservative_open_water_m=round(cove_x-x1,4)),
        retained_coast=oldwalk,routes=totals,loops=loop_stats)
