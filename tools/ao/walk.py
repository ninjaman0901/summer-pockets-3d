from layout import *
r=read('mountain_route',A)
m=np.array(r['centerline']);go=np.array(r['passage']);h=Field(A,'ground MountainTrail')
stems=np.vstack([np.array(read('ao_woods',A)['stems']),np.array(read('ao_poles',A))])
def points(q):
 p=resample(xz(q),.31)
 return np.column_stack((p[:,0],h(p),p[:,1])).round(5)
def segment(knots):
 p=points(curve(knots))
 gap=norm(xz(p)[:,None,:]-stems[:,[0,2]])-stems[:,3]; ix=np.unravel_index(gap.argmin(),gap.shape)
 print('offpath',np.round([gap.min(),length(p)[-1],np.max(abs(np.diff(p[:,1])/np.diff(length(p))))],3),p[ix[0]],stems[ix[1]])
 return p
off=segment([xz(m[-1]),[-101.5,106.5],[-106.7,102.3],[-114.,100.7],[-118.3,104.],[-111.5,106.],[-99.,101.],[-90.,100.5],[-80.5,102.5],[-67.68,105.],[-58.1,112.],[-63.4,116.3],[-77.6,119.],[-89.,120.5],[-98.5,119.8],[-109.5,118.5],[-116.,115.8],[-103.,114.5],xz(m[-1])])
forest=segment([xz(m[575]),[-130.,118.6],[-127.,119.36],[-123.,120.3],[-119.5,120.3],[-117.,113.],xz(m[690])])
for start,key in [(0,'aofull'),(478,'ao')]:
 legs=[]
 def add(name,p):legs.append([name,p])
 add('from lower wood to fork',m[start:FORK+1])
 add('continue beyond the roots to the spring',go)
 add('return to root junction',go[::-1])
 add('brush and fork trail',m[FORK:636])
 add('clearing and shrine',m[635:])
 add('both shoulders and behind the tree, without a path',off)
 add('open grass, heading west',m[690:][::-1])
 add('through the trees, without a path',forest[::-1])
 add('back to the maintained road',m[FORK:576][::-1])
 add('return on foot',m[start:FORK+1][::-1])
 write('hillside_'+key,legs,P/'tests')
