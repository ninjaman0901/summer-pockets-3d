"""Footprint diagnostics only. No engine/edits. Run under I with -B and BLAS single-threaded."""
from contextlib import redirect_stdout
import io
from numeric import *
import cape_refined as cr, inland as il
def combined():
 A=cr.candidate()
 with redirect_stdout(io.StringIO()):il.main()
 change=np.isfinite(il.A)&(np.abs(il.A-ori)>1e-8)
 assert not np.any(change&(abs(A-ori)>1e-8))
 A[change]=il.A[change]
 assert np.array_equal(np.isnan(A),np.isnan(ori))
 return A
def false_skin(X,Z):
 mm=GLB(p/'AnimeTerrainDressing.glb'); v=mm.read('GrassTerrain'); f=mm.read('GrassTerrain','indices')[:442]
 out=np.full_like(X,-900.,dtype=float)
 for tri in v[f].astype(float):
    x,y,z=tri[0];(u,r,w),(a,b,c)=tri[1:]-tri[0]
    ix=np.flatnonzero((X>=tri[:,0].min())&(X<=tri[:,0].max())&(Z>=tri[:,2].min())&(Z<=tri[:,2].max()))
    xx=X[ix]-x;zz=Z[ix]-z;den=u*c-a*w
    s=(c*xx-a*zz)/den;t=(u*zz-w*xx)/den
    valid=(s>=-1e-7)&(t>=-1e-7)&((s+t)<=1.0000001)
    out[ix[valid]]=np.maximum(out[ix[valid]],(y+s*r+t*b)[valid])
 return out
def diagnostic():
 A=combined()
 g=GLB(p/'ground.glb')
 v=g.read('IslandGround-col').astype(float)
 f=g.read('IslandGround-col','indices')
 centers=v[f].mean(1)
 n=centers[:,0];s=centers[:,2]
 defi={'inland':((n>-257)&(n<-165)&(s>80)&(s<np.interp(n,[-265,-230,-215,-212,-208,-170,-155],[98,120,107,103,96,96,87]))&~((s<=84)&(n< -231)),[passway,np.asarray(load('woodlane')['lane'])]),'cape':((n>-129)&(n< -68)&(s>216)&(s<270)&(n>np.interp(s,[210,226,242,256,270],[-121,-129,-129,-125,-117])), [spur,stair,wharf])}
 for zone,(mask,axes)in defi.items():
  q=f[mask];cc=centers[mask]
  x,y,z=cc.T
  D=np.minimum.reduce([dline(x,z,line)for line in axes])
  area=np.full(len(x),2.)
  edges={};neighbors=[[]for _ in q]
  for i,(a,b,c) in enumerate(q):
    for k1,k2 in [(a,b),(b,c),(c,a)]:
      k=(min(k1,k2),max(k1,k2))
      if k in edges:
        u=edges[k];neighbors[i].append(u);neighbors[u].append(i)
      else:edges[k]=i
  fake=false_skin(x,z)-h(ori,x,z) if zone=='inland' else np.zeros_like(x)
  for sk,label in [(ori,'I'),(A,'candidate')]:
    angle=gradepoint(sk,x,z)
    for th in (32.,35.,40.):
      viable=(angle<th)&(h(sk,x,z)>1.)
      if label=='I':viable&=(fake<.45)
      seen=np.zeros(len(x),bool); comps=[]
      for i in np.flatnonzero(viable):
        if seen[i]:continue
        seen[i]=True;stack=[i]; ids=[i]
        while stack:
          u=stack.pop()
          for t in neighbors[u]:
            if seen[t] or not viable[t]:continue
            seen[t]=True; stack.append(t);ids.append(t)
        comps.append(np.array(ids))
      ids=max(comps,key=len)
      print(zone,label,th,'mesh area',area.sum(),'viable',area[viable].sum(),'largest',area[ids].sum(),'off6',area[ids][D[ids]>6].sum(),'off10',area[ids][D[ids]>10].sum(),'off15',area[ids][D[ids]>15].sum(),'maxdist',round(D[ids].max(),2),'axes_min',round(D[ids].min(),2))
 xx,zz=np.meshgrid(np.arange(-244.,-164.,.2)+.1,np.arange(77.,111.,.2)+.1,indexing='ij')
 x=xx.ravel();z=zz.ravel();d=false_skin(x,z)-h(ori,x,z)
 print('old projected footprints on 0.2m grid',[(level,round(sum(d>level)*.04,1)) for level in [.01,.05,.3,.45,1.,1.65,1.8,3.,5.]])
 ri=np.argmax(d);print('max gap',round(d[ri],3),x[ri],z[ri])
 wp=np.array(load('woodlane')['forest']);wl=np.array(load('woodlane')['lane'])
 route=[wp[184,::2],[-251,104],[-243,101],[-235,101],[-226,97],[-218,94],[-211,91],[-207,92],[-197,89],[-187,89],[-178,87],[-168,83],[-164.5,78.5],wp[12,::2]]
 x,z,L=line(route,ds=.05);di=false_skin(x,z)-h(ori,x,z); print('along route 114m, fake>.45m',round(L*(di>.45).mean(),2),'fake>1.65m',round(L*(di>1.65).mean(),2),'max',round(di.max(),2))
if __name__=='__main__':diagnostic()
