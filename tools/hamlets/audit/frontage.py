"""Report how the three groups meet along the public streets. A diagnosis, not a visual acceptance criterion.
From a project root: python -B /tmp/kscan_qa/frontage.py [--data proof/hamlets/measure] [--cross].
Works on the supplied street/door survey only; it does not launch or modify the game.
"""
import argparse,heapq,itertools,sys
from pathlib import Path
import numpy as np
from build import HERE,Net,load,store,group,xyz,xz,norm,st,ds
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--data',type=Path,default=Path('proof/hamlets/measure'))
ap.add_argument('--out',type=Path,default=HERE/'frontage_report.json')
ap.add_argument('--snap',type=float,default=.155);ap.add_argument('--vertical',type=float,default=.225)
ap.add_argument('--door-snap',type=float,default=.23);ap.add_argument('--cross',action='store_true')
a=ap.parse_args();roads=load(a.data/'streets.json');doors=load(a.data/'doors.json')
if not roads or not doors:sys.exit('Missing surveyed roads or doors')
g=Net(roads,a.snap,a.vertical)
if a.cross:g.atgrade_crossings()
g.pin('@entrance',np.asarray(next(iter(roads.values()))[0],float),.23)
for k,path in doors.items():g.pin(k,np.array(path[0],float),a.door_snap)
g.finish();homes={k:g.marks[k]for k in sorted(doors)}
def dijkstra(sources):
    owner={i:k for k,i in sources.items()};queue=[(0.,i)for i in owner];heapq.heapify(queue);dist={i:0. for i in owner}
    while queue:
        d,i=heapq.heappop(queue)
        if d>dist[i]:continue
        for j,w in g.adj[i].items():
            if d+w<dist.get(j,1e20):
                dist[j]=d+w;owner[j]=owner[i];heapq.heappush(queue,(dist[j],j))
    return dist,owner
def summary(x):
    vals=np.array(x,float);return dict(zip(('p0','median','p90','p100'),xyz(np.percentile(vals,[0,50,90,100]))))
pairs={};clusters={};worst=[];fronts={}
for area in sorted({group(k)for k in homes}):
    own={k:i for k,i in homes.items()if group(k)==area};clusters[area]=own
    for k,i in own.items():
        dest=np.asarray(doors[k][-1]);pos=g.pts[i];seq=doors[k]
        d1=ds(dest,pos);d2=float(st(seq)[-1]);direct=g.near(dest)
        fronts[k]=dict(access_ground_xz_m=round(d2,3),start_to_landing_xz_m=round(d1,3),dy_from_street_m=round(float(dest[1]-pos[1]),3),public=xyz(pos),landing=xyz(dest))
for k,m in itertools.combinations(clusters,2):
    d,owner=dijkstra(clusters[k]);other=min(clusters[m],key=lambda j:d[homes[j]]);i=homes[other];first=owner[i]
    path=g.closest(homes[first],{i});p=np.array([g.pts[j]for j in path])
    pairs[k+'_'+m]=dict(nearest_public_feet=[first,other],via_road_m=round(d[i],3),direct_xz_m=round(ds(p[0],p[-1]),3),street_elevation_change_m=round(float(p[-1,1]-p[0,1]),3),path=xyz(p))
d,owner=dijkstra(homes)
for i,edges in g.adj.items():
    for j,w in edges.items():
        if i>=j:continue
        # Max over a linear edge of min(distance via u, distance via v).
        s=np.clip((d[j]+w-d[i])*.5,0.,w);far=g.pts[i]+(g.pts[j]-g.pts[i])*s/w
        worst.append((float(min(d[i]+s,d[j]+w-s)),i,j,far))
worst.sort(key=lambda r:-r[0]);gaps=[]
for dist,i,j,p in worst:
    if len(gaps)>=6:break
    if all(ds(np.array(r['at']),p)>9 for r in gaps):
        gaps.append(dict(closest_frontage_along_roads_m=round(dist,3),at=xyz(p),nearest_by_either_end=sorted({owner[i],owner[j]})))
stats={}
for area,ids in clusters.items():
    stats[area]=dict(n=len(ids),approach_m=summary([fronts[k]['access_ground_xz_m']for k in ids]),street_to_door_dy_m=summary([fronts[k]['dy_from_street_m']for k in ids]))
print('Approach distances, including private yards, from attached street point to threshold:',stats)
for key,r in pairs.items():print(key,*r['nearest_public_feet'],'along street:',r['via_road_m'],'m; straight:',r['direct_xz_m'],'m')
print('Maximum distance from public line to nearest supplied doorstep turn-off:',gaps[0] if gaps else 'none')
store(a.out.resolve(),dict(note='Survey geometry only, not controller testing. A gap is public-street distance to a doorstep turn-off, not actual view distance to the nearest house. Multiple doors may share the same approach.',group_summary=stats,group_connections=pairs,unfronted_review_spots=gaps,frontages=fronts))
