"""Walk from retained forest edge into the sea aperture. No scene geometry or tree changes."""
from common import *
f=Field(A,'ground')
t=read('cape_woods',A)['qa_walks']
w=np.asarray(t['woodland']['xyz'])
def launch(a):
 p=resamp(np.asarray(a,float),.492);return np.c_[p[:,0],f(p),p[:,-1]]
axis=[w[23,::2],[-69.5,280.],[-67.,284.],[-67.2,286.8],[-67.22,287.30],w[44,::2]]
paths=[('within canopy',w[:24])]+[(name,launch(axis[i:i+2])) for i,name in enumerate(['under leaves','last bend','tower aperture','past aperture','seaward margin'])]+[('to old court',w[44:])]
for k,path in paths: print(k,len(path),round(arc(path)[-1],3),round(abs(np.diff(path[:,1])/np.diff(arc(path))).max(),3))
assert all(dist(a[-1],b[0])<.06 for (_,a),(_,b) in zip(paths,paths[1:]))
wr('hillside_reveal',[[k,put(q)] for k,q in paths]+[[k+' return',put(q[::-1])] for k,q in paths[::-1]],P/'tests')
cams=read('final_views',Q)
cams=[r for r in cams if not r[0].startswith('tipstep')]
for i,pt in enumerate([axis[1],axis[2],[-67.13,285.8],axis[3],axis[4],[-66.6,287.75],axis[5]]):
 x,z=pt;y=f(np.array([[x,z]]))[0]+1.65
 cams.append(['tipstep%d'%i,x,round(float(y),4),z,(-69.32-x)*10/(322.43-z),1.80,10.,60.])
wr('final_views',cams,Q)
wr('slotlook',[r for r in cams if r[0].startswith('tipstep')],Q)
