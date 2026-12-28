from pathlib import Path
import numpy as np,json,sys
from collections import defaultdict,deque
G=Path(sys.argv[1]);D=Path(sys.argv[2]);sys.path.insert(0,str(G/'tools'))
from ground_sampler import GLB, GroundSampler
g=GLB(D/'KamomeCove.glb');a=json.load(open(D/'audit.json'));C='KamomeSolids-colonly';k=a['groups'][C]['precoast_triangles']
T=g.read(C)[g.read(C,'indices')[k:]].astype(float);pre=g.read(C)[g.read(C,'indices')[:k]].astype(float);S=GroundSampler(G)
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
for grade in (40.,45.,50.,55.):
 active=n[:,1]>np.cos(np.deg2rad(grade));faces=np.where(active)[0].tolist();vert=defaultdict(set)
 for i in faces:
    for v in T[i]:
        vert[tuple(v)].add(i)
 seen=set(); rows=[]
 for i in faces:
    if i in seen:continue
    comp=set([i]);seen.add(i);q=deque([i])
    while q:
        j=q.popleft()
        for v in T[j]:
            for k in vert[tuple(v)]:
                if k in seen:continue
                seen.add(k);comp.add(k);q.append(k)
    xyz=T[list(comp)].reshape(-1,3);x,y,z=xyz.T;h=S.old(x,z)
    overlaps=((y>=0.)&(y<h+.38)).any()
    beach=((x>=-302.)&(x<=-262.)&(z>=172.75)&(z<=187.25)&(y<2.6)).any()
    rows.append([len(comp),overlaps,beach,np.min(y),np.max(y),np.min(z),np.max(z)])
 rows=np.array(rows);j=rows.argmax(0)[0]
 print('slope',grade,'walkable',len(faces),'components',len(rows),'shore+beach',np.sum((rows[:,1]>0)&(rows[:,2]>0)),'largest',np.round(rows[j],2).tolist())
