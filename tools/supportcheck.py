from pathlib import Path
from collections import Counter,defaultdict
import numpy as np,json,sys
G=Path(sys.argv[1]);D=Path(sys.argv[2]);sys.path.insert(0,str(G/'tools'));from ground_sampler import GLB,GroundSampler
g=GLB(D/'KamomeCove.glb');a=json.load(open(D/'audit.json'))['groups'];E='EarthRock';C='KamomeSolids-colonly';S=GroundSampler(G)
q=g.read(E);T=g.read(C)[g.read(C,'indices')[a[C]['precoast_triangles']:]];p=q[g.read(E,'indices')[a[E]['precoast_triangles']:]]
m=T.min(1);g0=T.max(1)
def height(xx,zz):
    xx,zz=np.broadcast_arrays(xx,zz)
    X=T[:,0,0];Z=T[:,0,2];AX=T[:,1,0]-X;AZ=T[:,1,2]-Z;BX=T[:,2,0]-X;BZ=T[:,2,2]-Z
    D=AX*BZ-BX*AZ;good=abs(D)>1.e-8
    out=[]
    for x,z in zip(xx.flat,zz.flat):
        ids=np.flatnonzero(good&(m[:,0]<=x+1.e-5)&(g0[:,0]>=x-1.e-5)&(m[:,2]<=z+1.e-5)&(g0[:,2]>=z-1.e-5))
        dx=x-X[ids];dz=z-Z[ids]; u=(dx*BZ[ids]-dz*BX[ids])/D[ids];v=(dz*AX[ids]-dx*AZ[ids])/D[ids];ok=(u>=-1.e-5)&(v>=-1.e-5)&(u+v<=1+1.e-5)
        y=T[ids,0,1]*(1.-u-v)+T[ids,1,1]*u+T[ids,2,1]*v
        out.append(np.max(y[ok],initial=-np.inf))
    return np.array(out).reshape(xx.shape)
def embed(pts):
    x,y,z=pts.T
    return np.fmax(S.old(x,z),height(x,z))-y
total=[];uns=[]
for i in range(12):
 base=q[9406+i*192:9406+(i+1)*192].reshape(4,12,4,3)[0,:,1]
 linked=[];touched=[];bad=[];examples=[]
 for j in range(12):
    b0,b1=base[j],base[(j+1)%12]
    probe=np.linspace(b0,b1,16)[1:-1]
    dd=embed(probe)
    if dd.min()>=-.01:
        touched.append(j);continue
    parents=np.flatnonzero(np.all(p[:,0]==b0,1)&np.all(p[:,1]==b1,1))
    if len(parents)==0:bad.append(j);examples.append((j,'no skirt'));continue
    row=p[parents[0]+2]
    bottom=np.linspace(row[1],row[0],16)[1:-1];d2=embed(bottom)
    dd2=np.maximum(dd,d2)
    # A second irregular buttress handling a notch in the west-facing wall.
    more=np.flatnonzero(np.all(p[:,0]==row[1],1)&np.all(p[:,1]==row[0],1))
    if len(more):
        other=p[more[0]+2]
        pts2=np.linspace(other[1],other[0],16)[1:-1]
        dd2=np.maximum(dd2,embed(pts2))
    if dd2.min()>=-.03:linked.append(j)
    else:
        bad.append(j);examples.append((j,np.round(dd2.min(),2),np.round(bottom[dd2.argmin()],2)))
 print('G ridge cap',i,'edges resting directly on island or rock',len(touched),'on attached shoulder',len(linked),'unseated',bad,examples)
 total.extend(touched+linked);uns.extend(bad)
print('Original 12 overhanging cliff bases,',len(total),'of 144 base edges continuously tied into real ground or the shared terrain shoulder. Remaining',len(uns))
