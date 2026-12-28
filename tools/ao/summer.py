from layout import *
# The open side of the pole road gets a few lower growing shrubs only.
data=read('ao_woods',A)
v=np.array(data['upper']);s=np.array(data['stems']);ok=~((v[:,2]>133)&(v[:,2]<138.7)&(v[:,0]>-144.0))
v[:,3]*=np.where((v[:,2]>137.0)&(v[:,0]>-145),.78,1.)
v[:,4]*=np.where(v[:,2]>137.,.61,1.)
data['upper']=v[ok];data['stems']=s[ok]
br=np.array(data['bushes'])
x,y,z=br[:,:3].T
mul=np.where((z>132.4)&(x<-125.),.54,1.)*np.where((x<-130.)&(z<128.),.79,1.)
br[:,1]-=.19*br[:,3]*(1.-mul);br[:,3]*=mul;br[:,4]*=(.55+.45*mul);data['bushes']=br.round(4)
# Dappled light at the foot of each trunk and the contact shadow of the standing altar.
x,z=np.meshgrid(np.linspace(-160.,-32.,1024),np.linspace(84.,148.,512))
shadow=np.fromfile(P/'lighting/ao_ceiling.dat',dtype='u1').reshape(512,1024,4)
root=np.exp(-1.62*(np.maximum(abs(x+98.65)-.54,0.)**2+np.maximum(abs(z-110.85)-.79,0.)**2))
shadow[:,:,1]=np.maximum(shadow[:,:,1],(255.*root).astype('u1'))
(P/'lighting/ao_ceiling.dat').write_bytes(shadow.tobytes())
# The meadow's fine seed-tips are denser where the rye is shorter.
spr=np.array(data['sprays']);a=spr[meadow(spr[:,0],spr[:,2])<-1.1].copy()
f=Field(A,'ground MountainTrail')
u=np.random.default_rng(82753).uniform
s=[]
for i in range(3):
 b=a.copy();b[:,[0,2]]+=u(-.37,.42,(len(a),2));b[:,1]=f(b[:,[0,2]])-.012
 b[:,3]=u(.095,.258,len(b))*(.77+.24*np.sin(a[:,2]*.33)+.126*i)
 b[:,4]=u(0.,6.28,len(b));b[:,5]=0;b[:,6]=u(1.14,1.95,len(b))
 b=b[(norm(b[:,[0,2]]-xz(shrine))>1.36)&(b[:,0]>-129)]
 s.append(b)
sel=meadow(spr[:,0],spr[:,2])<-.9
spr[sel,3]*=.81
data['sprays']=np.vstack([spr]+s).round(4)
write('ao_woods',data)
print(len(data['upper']),'trees',len(data['sprays']),'sprays')
