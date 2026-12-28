"""One displaced indexed surface shared by lighting, movement and foot queries.
West forest pass, Kamome fork and club landing remain from L, triangle for triangle.
Views are decorative only; no extra floor is put under the protagonist."""
from layout import *
def save(g,edits,path):
 doc=g.doc;buff=bytearray()
 for i,a in enumerate(doc['accessors']):
  v=np.ascontiguousarray(edits[i] if i in edits else g.access(i))
  b=doc['bufferViews'][a['bufferView']]
  assert not b.get('byteStride') and not a.get('byteOffset',0) and len(v)>0
  assert np.isfinite(v).all()
  buff.extend(b'\0'*(-len(buff)%4));b.update(byteOffset=len(buff),byteLength=v.nbytes)
  a.update(count=len(v),componentType={'<u2':5123,'<u4':5125,'<f4':5126,'|u1':5121}[v.dtype.str])
  if 'min' in a:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  buff.extend(v.tobytes())
 buff.extend(b'\0'*(-len(buff)%4));doc['buffers'][0]['byteLength']=len(buff)
 h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
 path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(buff),len(h),b'JSON')+h+struct.pack('<I4s',len(buff),b'BIN\0')+buff)
def trim(g,k,keep,ed):
 m=g.meshes[k];ix=g.read(k,'indices')[keep];ids=np.unique(ix)
 for _,j in m['attributes'].items():ed[j]=np.ascontiguousarray(g.access(j)[ids])
 ed[m['indices']]=np.searchsorted(ids,ix).astype(ix.dtype).reshape(-1,1)
def extent(p):return np.round((xz(p)-[X[0],Z[0]])/step).astype(int).T
def footnear(X,Z,pts):
 return foot(X,Z,np.vstack((pts[::4],pts[-1])),8.)
step=1/3;X=np.arange(-218*3,-33*3+1)/3.;Z=np.arange(76*3,170*3+1)/3.
def build():
 x,z=np.meshgrid(X,Z,indexing='ij')
 bgrid=grid(GLB(I/'ground.glb').read('IslandGround-col'))
 base=sample_field(bgrid,XS,ZS,x,z)
 g=GLB(I/'MountainTrail.glb');name='MountainEarth-col';p0=g.read(name).astype(float)+[-150.,0.,130.];i,j=extent(p0)
 raw=base-.30;raw[i,j]=p0[:,1];assert np.isfinite(raw).all()
 pts0=g.read(name,'indices')
 under=np.maximum(base,raw)
 # Make the summit into a single broad shoulder. The northern and southern
 # forest edges have independent gradients; there is no circular crater wall.
 u=(x+95.2);v=z-(110.7+.033*u+.64*np.sin(.186*x))
 roll=pitch(x,z)
 R=(abs(u/43.8)**2.87+abs(v/np.where(v>0.,15.15,16.2))**2.87)**(1./2.87)
 rad=R*16.2
 brow=sm(10.,20.,rad)
 reach=np.hypot(x-tree[0],z-tree[2])
 edge=np.maximum(rad-15.2+.63*roll*brow,0.)
 target=42.99-.0035*u-.008*v+roll*.97-.43*np.cos(.083*x+.66)*np.cos(.134*z-.17)
 target-=.00365*rad**2
 target+=.16*np.sin(.47*x+.14*z)*brow
 # Soften the tree knoll into the surrounding lawn; keep the front niche stable.
 target=mix(tree[1],target,sm(3.5,9.1,reach))
 # The upper wood rises slightly on both arms before falling away to the lower village.
 edge_weight=sm(0.,5.,edge)
 target-=.092*edge**2+.049*edge*edge_weight*roll
 target+=.42*np.sin(.28*x-.17*z)*sm(16.,24.,rad)
 # Restrict the lift on the southern rim, behind the existing independent C07 deck.
 # This also makes the original forest fork and shoreline invariant.
 south=sm(-139.,-121.,x)*sm(-76.,-91.,x)
 lim=sm(134.0-6.9*south,122.8-3.7*south,z)
 west=sm(-145.,-134.,x)
 weight=sm(77.,95.,z)*sm(-35.,-51.,x)*sm(-152.,-136.,x)*lim
 # A convex blend with existing surface, preserving west side spring recess and walk tracks.
 strength=sm(0.,.35,np.maximum(target-base+.30,raw-base+.30))
 new=np.maximum(base-.30,target)
 want=mix(raw,new,weight*strength)
 # West entrance saddle, discreet secondary thread in the undergrowth.
 bd,bs,bh,side=footnear(x,z,branch)
 # Softly join to spring without drawing a road across the central meadow.
 gd,gs,gh,ga=footnear(x,z,gray)
 oldmask=(1-sm(1.7,3.15,gd))*sm(3.,12.,gs)
 trans=sm(0.,2.48,bs)*sm(36.4,26.4,bs)*sm(7.5,2.7,bd)
 shoulder=.26*np.cos(.57*x+.13*z)*sm(.97,2.93,bd)+.5*sm(.95,2.9,bd)*sm(0.,5.,bs)
 planted=bh+shoulder-.016*np.minimum(1.5,bd)**2
 want=mix(want,planted,trans)
 want=mix(want,raw,oldmask*sm(2.1,.65,bs))
 # Strip remnant old crest under the entrance itself.
 dnew=meadow(x,z)
 # A tree-lined natural lip allows the east side to extend further.
 blend=sm(5.,-.6,dnew)*sm(-139.,-121.,x)*lim
 want=mix(want,np.maximum(base+.02,target),blend)
 want=mix(want,planted,trans*sm(3.70,1.65,bd))
 # Preserve the old hairpin's shoulders, spring and the full C07 campus footprint.
 protect=sm(0.12,3.33,np.hypot(np.maximum(-121.-x,np.maximum(x+89,0)),np.maximum(127.4-z,0)))
 keep_road=sm(1.36,2.86,gd) + (1.-sm(1.36,2.86,gd))*sm(2.0,3.5,bs)*sm(2.1,.83,bd)
 guard=sm(1.55,4.,np.hypot(x+141.11,z-118.43))
 h=mix(raw,want,protect*keep_road*guard)
 # Existing sharp summit kinks are derived from the other side of the old hairpin;
 # soften outside the physical roadway, never push another cliff through a canopy.
 smoothable=sm(-145.,-134.,x)*sm(-35.,-50.,x)*sm(78.,89.,z)*sm(133.,123.,z)
 smoothable=np.maximum(smoothable,sm(5.9,2.,bd)*sm(.24,1.8,bs)*sm(34.,25.,bs))
 smoothable*=protect*sm(.74,2.85,bd)*sm(1.43,3.6,gd)*guard*sm(4.,7.,reach)
 for _ in range(6):
  h=mix(h,cv2.GaussianBlur(h,(0,0),1.7),smoothable)
 # At the southern hairpin the dirt fork rises from the road without cutting its gutter.
 weight0=sm(0.01,.9,bs)*sm(34.,26.,bs)*sm(1.72,.84,bd)
 h=mix(h,planted,weight0)
 h=mix(h,raw,sm(.42,.08,gd)*sm(3.,.84,bs))
 h=np.where((protect<1.e-7)|(abs(h-raw)<1.e-8),raw,np.maximum(h,base-.30))
 # Keep the five occupied hamlet plots and the inner ring at their exact foot level.
 # The crown opens above an irregular woodland ascent, not a front-facing vertical cap.
 y_fall=78.+.64*np.sin(.11*x)+.52*np.cos(.28*x)+5.5*sm(-76.,-58.,x)*sm(-36.,-49.,x)
 theta=sm(y_fall,98.1+2.0*np.sin(.12*x)+4.2*sm(-78.,-55.,x),z)
 ramp=np.maximum(base-.30,mix(4.08+sm(-75.,-56.,x)*1.9,target,theta))
 # Existing ground is intentionally left exposed at the toe.
 h=mix(h,ramp,sm(-151.,-136.,x)*sm(-37.,-53.,x)*sm(101.,95.,z))
 # The occupied north rim cannot be lengthened through the lower houses.
 # Pull the spur back and lean two different gullies into the forested bank.
 xwave=.56*np.sin(.137*x+.41*z)+.22*np.sin(.71*x+.21*z)
 ledge1=87.6+1.3*np.cos(.53+.14*x)+.35*xwave
 ledge2=92.45+.64*np.sin(.25*x+.27)+.45*xwave
 u0=sm(-149.,-134.,x)*sm(-39.,-54.,x)
 u1=sm(80.,86.,z)*sm(99.45,94.1,z)
 legacy=np.maximum(under,base-.3)
 shelfcut=sm(2.8,.0,abs(z-ledge1))*.93+sm(2.1,.25,abs(z-ledge2))*1.15
 eastrise=1.31*np.cos(.16*x+.25*z)+.79*np.sin(.51*x-.2*z)
 angle=sm(80.+3.2*sm(-68.,-58.,x),99.+1.46*np.sin(.25*x)+1.03*sm(-70.,-58.,x),z)
 alt=mix(h,mix(7.68+4.9*sm(-57.,-75.,x),target,angle),.43)
 alt+=eastrise*.81+np.sin(.57*x+.65*z)*.44-shelfcut
 newbank=mix(legacy,alt,sm(81.,90.,z)*(.58+.17*xwave))
 blend0=sm(90.,97.86,z)
 if "--western-only" not in sys.argv:h=mix(h,np.maximum(base-.30,mix(newbank,alt,blend0)),u0*u1)

 protect_homes=np.ones_like(x)
 for row in read('hamlets'):
  X0,Y0,Z0=row['p']
  if -157<X0<-34 and 67<Z0<90:
   protect_homes*=sm(0.15,10.25,np.hypot(np.maximum(0.,abs(x-X0)-4.4),np.maximum(0.,abs(z-Z0)-4.3)))
 h=mix(raw,h,protect_homes*sm(76.6,80.,z))
 h=np.where((z>=134.)|(x<=-152.),raw,h)
 delta=abs(h-raw)
 assert delta[:3].max()==0 and delta[:,-2:].max()==0 and delta[-3:].max()==0
 assert delta[(x>=-120)&(x<=-89)&(z>127.7)].max()<1.e-6
 # Exact triangles from L on the preserved half, new triangles and full normals elsewhere.
 ids=np.arange(x.size).reshape(x.shape);a,b,c,d=ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]
 odd=(np.indices(a.shape).sum(axis=0)&1).astype(bool)
 fs=np.stack((np.stack((a,b,np.where(odd,d,c)),-1),np.stack((np.where(odd,b,a),c,d),-1)),axis=2).reshape(-1,3)
 # Indexed canonical faces. Also preserve the outer edge of all existing triangles.
 boundary=(h-base).ravel()[fs].max(axis=1)>-.187
 oldfaces=ids[i,j][pts0]
 oldareas=(x.ravel()[oldfaces].mean(1)<-151.)|(z.ravel()[oldfaces].mean(1)>133.7)
 newareas=(x.ravel()[fs].mean(1)>=-151.)&(z.ravel()[fs].mean(1)<=133.7)
 tri=np.vstack([oldfaces[oldareas],fs[newareas&boundary]])
 selected,order=np.unique(tri,return_inverse=True);sel=np.unravel_index(selected,x.shape)
 vertices=np.c_[x[sel]+150,h[sel],z[sel]-130.]
 faces=order.reshape((-1,3));faces=np.array(faces,dtype='<u4')
 # Sward mixer uses linear RGB for old soil. UV.x = slate passing path, UV.y = opening tint.
 color=np.zeros((*x.shape,3));color[:]=[.113,.227,.079];color[i,j]=g.read(name,'COLOR_0')
 upper=sm(-156.,-140.,x)*sm(136.,128.,z)
 upper=np.maximum(upper,sm(2.45,1.08,bd))
 upper=np.maximum(upper,sm(3.1,1.44,gd)*sm(0.,5.,gs))
 upper*=sm(76.,85.,z)
 noise=.074*np.sin(x*1.18+.71*z)+.12*np.sin(z*.83-.61*x)+.058*np.cos(.4*z-1.22*x)
 field=sm(4.2,-1.8,dnew)*sm(1.5,5.,bd)*sm(-134.,-128.,x)
 c=np.stack((.111+.072*field+.047*noise,.238+.105*field+.062*noise,.079+.017*field+.045*noise),-1)
 dirt=sm(.99,.42,bd+noise*.82)*sm(33.3,24.,bs)
 # 2.4 m existing grey walking road. It is NOT extended to the sacred tree.
 passway=sm(1.48,1.05,gd)*sm(.24,7.5,gs)*sm(length(gray)[-1]+.01,length(gray)[-1]-3.5,gs)
 c=mix(c,np.array([.39,.291,.197]),dirt[...,None]*.94)
 c=mix(c,np.array([.38,.331,.267]),sm(1.5,.82,gd)[...,None]*sm(10.,0.,gs)[...,None])
 c=mix(color,c,upper[...,None])
 c=mix(c,np.array([.146,.255,.11]),(sm(3.3,1.39,gd)*passway)[...,None])
 # This old service tributary continues to a natural stopping point by the spring.
 c=mix(c,np.array([.343,.306,.244]),(sm(1.27,.6,gd)*sm(length(gray)[-1]-5.,length(gray)[-1],gs))[...,None])
 rgb=c[sel];uv=np.stack((passway,field),-1)[sel]
 dx,dz=np.gradient(h,step);nrm=np.stack((-dx,np.ones_like(x),-dz),-1)
 nrm=nrm/norm(nrm)[...,None];nrm[i,j]=mix(g.read(name,'NORMAL'),nrm[i,j],sm(0.,.012,cv2.dilate(delta,np.ones((3,3),'u1'))[i,j])[:,None])
 attrs=g.meshes[name];indices=attrs['indices']
 ed={attrs['attributes']['POSITION']:vertices.astype('<f4'),attrs['attributes']['NORMAL']:nrm[sel].astype('<f4'),
     attrs['attributes']['COLOR_0']:rgb.astype('<f4'),indices:faces.reshape(-1,1)}
 uid=len(g.doc['accessors']);g.doc['accessors'].append({'bufferView':len(g.doc['bufferViews']),'componentType':5126,'count':len(uv),'type':'VEC2'})
 g.doc['bufferViews'].append({'buffer':0,'byteLength':0,'target':34962})
 attrs['attributes']['TEXCOORD_0']=uid
 ed[uid]=np.asarray(uv,dtype='<f4')
 for k in ['WornStone','WoodlandFringe']:
  # Retire fragments from the superseded summit path, including old lies in the grass.
  p=g.read(k)+[-150,0,130];t=g.read(k,'indices');m=p[t].mean(1)
  xx,yy,zz=m.T
  keep=(xx<-156.)|((zz>138.6)&(xx< -131.7))|((zz>141.65)&(xx<-126.8))
  trim(g,k,keep,ed)
 save(g,ed,A/'MountainTrail.glb')
 np.savez_compressed(P/'source_blender/village/mountain_heights.npz',old=np.load(L/'source_blender/village/mountain_heights.npz')['old'],raised=h.astype('<f4'),extent=[X[0],Z[0],step])
 np.savez_compressed(Q/'measure/plate.npz',X=X,Z=Z,low=base,old=under,H=np.maximum(base,h),meadow=dnew,gray=passway,hidden=dirt)
 f=Field(A,'ground MountainTrail')
 def sit(pts):
  return np.column_stack((pts[:,0],f(pts),pts[:,-1]))
 def H(x,z):return float(f([x,z]))
 grass=curve([branch[-1,::2],[-115.,111.35],[-108.,110.7],[-100.59,110.85]])
 way=np.vstack([allwalk[:FORK+1],branch[1:],sit(resample(grass,.245)[1:])])
 way=sit(way); dist=length(way)
 newdict=dict(old,centerline=way.round(5),stations_m=dist.round(5),horiz_m=round(dist[-1],3),bounds_xz=[-218.,76.,-33.,170.],clearing_center=tree,clearing_radius=12.3,passage=sit(lane[FORK:]).round(5),clearing_entry=FORK+116,visible_end=FORK+128,fork=FORK)
 write('mountain_route',newdict)
 print('Mesh:',len(vertices),len(faces),'max_B',h.max(),'way',dist[-1],way[-1])
 print('preserved',np.max(abs(f(lane)-lane[:,1])),'branch max slope',np.max(abs(np.diff(way[FORK:,1])/np.diff(dist[FORK:]))))
 print('club',f([[-120.25,136.8],[-116.,136.3],[-106.2,135.3]]),'fork',way[FORK])
 for label,q in [('foot',lane),('dirt',branch),('meadow',grass)]:
  actual=sit(q);hgt=actual[:,1];st=length(actual)
  print(label,'Δy=',hgt[-1]-hgt[0],np.percentile(np.diff(hgt)/np.diff(st),[0,25,50,75,95,100]),'steepest',actual[np.argmax(abs(np.diff(hgt)/np.diff(st)))])
 for xv in np.arange(-145,-42,10):
  print('%4d'%xv, ' '.join('%4.1f'%y for y in f([[xv,zv] for zv in np.arange(80,136,3)])))
 if '--bend' in sys.argv:
  from make_bend import build as bend
  columns=bend(A/'AoBend.glb',sit(gray),FORK-BENDSTART,sit(branch),H)
  write('ao_poles',[[p[0],H(*p[:2]),p[1],p[2]] for p in columns])
if __name__=='__main__': build()
