from numeric import *
import numeric as m
from ground_sampler import GroundSampler
def main():
 global A,delta,X,Z,upslope,e,mask,WOUT
 m.setup(-280,-148,62,126); X,Z,O=m.X,m.Z,m.O
 g=GLB(p/'AnimeTerrainDressing.glb')
 f=g.read('GrassTerrain','indices');V=g.read('GrassTerrain')
 assert (f[:442]<281).all() and (f[442:]>=281).all()
 maskH=O.copy()
 for pts in V[f[:442]].astype(float):
    x,y,z=pts[0];(u,v,w),(a,b,c)=pts[1:]-pts[0];ad=u*c-a*w
    dx=X-x;dz=Z-z
    t=(dx*c-dz*a)/ad;s=(dz*u-dx*w)/ad
    valid=(s>=-1e-7)&(t>=-1e-7)&(s+t<1.00000001)
    maskH[valid]=np.maximum(maskH[valid],(y+t*v+s*b)[valid])
 dr=dline(X,Z,passway); dl=dline(X,Z,np.array(load('woodlane')['lane']));dm=dline(X,Z,mount)
 # Wide mesh protections around frontages and mountain-trail cells
 allowed=(dr>4.2)&(dl>5.0)&(dm>5.)&(Z>=78)&(Z<=114)&(X>=-258)&(X<=-162)&~((Z<=86)&(X< -230))&~((X>=-211)&(Z>=94))
 for k in ('Stonework','TimberWood','GrassTerrain'):
   q=g.read(k).astype(float)
   if k=='TimberWood':q=np.vstack([q[:1260],q[1692:]])
   if k=='GrassTerrain':q=q[281:]
   x,y,z=q.T
   roots=q[(x>-272)&(x<-155)&(z>75)&(z<120)&((y-h(ori,x,z))<1.3)]
   for x,y,z in roots:
    allowed &= (abs(X-x)>=2.001)|(abs(Z-z)>=2.001)
 nh=maskH-O
 # Diffuse the three isolated peaks into an underlying irregular saddle
 def blur(q):
    return (np.roll(q,1,0)+np.roll(q,-1,0)+np.roll(q,1,1)+np.roll(q,-1,1)+q*4)/8
 smooth=nh.copy()
 for i in range(4):smooth=blur(smooth)
 shoulder= .78*np.exp(-((X+218)/22)**2-((Z-94)/10)**2) + .38*np.exp(-((X+185)/18)**2-((Z-89)/10)**2)
 # Fill below the old overlay with gentle, rooted undulations instead of a fresh road.
 T=O+.68*smooth+.14*nh+shoulder
 H=m.optimize(T,allowed,np.ones(len(m.tri)),maxg=.445,niter=340)
 A=m.shape(H);delta=H-O;mask=allowed;upslope=maskH
 area=(m.tZ>78)&(m.tZ<116)&(m.tX>=-257)&(m.tX<=-166)&(dr.ravel()[m.tri].mean(1)>2.25)&(m.tZ<np.interp(m.tX,[-265,-230,-215,-212,-208,-170,-155],[98,120,107,103,96,96,87]))&~((m.tZ<=84)&(m.tX< -231))
 m.stat(H,area)
 print('active minmax delta',delta[allowed].min(),delta[allowed].max(),'changed points',sum((abs(delta)>.05).ravel()),'affected >.05 triangles',sum(abs(delta.ravel()[m.tri].mean(1))>.05)*2)
 for poly in [passway,mount,ring,np.array(load('woodlane')['lane']),np.array(load('kamome_route_waypoints')['walk_waypoints'])]:
   x,y,z=poly.T; print(poly[0].round(2), 'max displacement',np.nanmax(abs(h(A,x,z)-h(ori,x,z))))
 for k in ('Stonework','TimberWood','GrassTerrain'):
   q=g.read(k).astype(float)
   if k=='TimberWood':q=np.vstack([q[:1260],q[1692:]])
   if k=='GrassTerrain':q=q[281:]
   x,y,z=q.T;df=h(A,x,z)-h(ori,x,z);bt=y-h(ori,x,z)
   print(k,'max below 1.3m',np.nanmax(abs(df[bt<1.3])),'min height on shift',min((bt-df)[abs(df)>.01],default='none'))
 q=GLB(p/'MountainTrail.glb').read('MountainEarth-col')+[-150.,0.,130.];x,y,z=q.T;print('MountainEarth-col',np.nanmax(abs(h(A,x,z)-h(ori,x,z))))
 for f,k in [('groves','trees'),('foothills','copses')]:
  x,y,z=np.array(load(f)[k])[:,:3].T;dd=h(A,x,z)-h(ori,x,z);print('affected',f,sum(abs(dd)>.005),sum(abs(dd)>1))
 w=load('woodlane');wp=np.array(w['forest']);wl=np.array(w['lane'])
 WOUT={'main':[wp[181,::2],[-251,108],[-243,103],[-235,101],[-226,97],[-218,95],[-207,93],[-197,89],[-187,89],[-178,87],[-167,86],wp[19,::2]],
 'ridge':[wp[161,::2],[-245,111],[-238,107],[-229,101],[-220,103],[-213,98],wp[96,::2]],
 'high':[wp[130,::2],[-226,111],[-232,100],[-222,94],[-211,88],[-207,82],wl[115,::2]],
 'east':[wp[76,::2],[-193,101],[-191,95],[-184,90],[-177,86],[-169,89],wp[32,::2]] }
 for name,line0 in WOUT.items():
    audit(line0,A,full=True,rad=.7,name=name)
    x,z,L=line(line0);D=np.minimum(dline(x,z,wp),dline(x,z,wl)); print('max off',D.max(),'gt10',L*(D>10).mean(),'delta fake',np.max(h(m.shape(maskH),x,z)-h(ori,x,z)), 'under fake',L*((h(m.shape(maskH),x,z)-h(ori,x,z))>1.65).mean())
if __name__=='__main__':main()
