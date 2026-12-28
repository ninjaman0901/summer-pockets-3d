from grade import *
from collections import Counter
import csv
def model(name):return GLB(O/(name+'.glb'))
def bind(skip=None):
    f=Field(A,'ground LaneGrade ShopGround')
    for name in ('SchoolBanks','CampusEntryGround'):
        b=model(name)
        for k in b.meshes:
            if not k.endswith('-col') or k==skip:continue
            p=b.read(k);t=b.read(k,'indices')
            if k=='GateRoad-col':p=local(p)
            f.add(k,p[t])
    return f
G=bind()
def rsamples(m,k):
    p=m.read(k)
    if k=='GateRoad-col':p=local(p)
    t=m.read(k,'indices')
    e=np.sort(np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()],1)
    ee,n=np.unique(e,axis=0,return_counts=True)
    h=p[ee[n==1]].astype(float)
    q=((h[:,1]-h[:,0])[:,None]*np.arange(0,1.0001,1/4)[None,:,None]+h[:,:1]).reshape(-1,3)
    ff=bind(k)
    d=q[:,1]-ff(q)
    print('boundary',k,len(q),'exposed',sum(d>.001),d.max().round(3),q[d.argmax()].round(3), 'nonmanifold',sum(n>2))
    a,b,c=p[t].astype(float).transpose(1,0,2)
    nn=np.cross(b-a,c-a);area=nn[:,1]/2
    assert np.min(area)>0
    gradient=np.degrees(np.arctan2(np.linalg.norm(nn[:,::2],axis=1),nn[:,1]));yold=F(p);rise=(p[:,1]-yold)
    active=(rise[t].max(1)>.012)
    imax=np.argmax(gradient*active)
    print('  grade',np.round(np.percentile(gradient[active],[50,95,99,100]),2),'worst at',a[imax].round(3),'area>75',np.sum(area[(gradient>75)&active]).round(2),'area>85',np.sum(area[(gradient>85)&active]).round(2),'max lift',rise.max().round(2),p[rise.argmax()].round(2))
    return q
def resident():
    houses=[];before=[];after=[]
    for h in H:
        if h.id[:2]=='La':continue
        q=rim(h,301);prior=h.y-F(q);current=h.y-G(q)
        before.extend(prior.ravel());after.extend(current.ravel())
        n=np.unravel_index(current.argmax(),current.shape)
        aft=' '.join('%5.2f'%w for w in current.max(1))
        print(h.id,'%5.2f->'%prior.max(),aft,' median %5.2f min %5.2f at'%(np.median(current),current.min()),q[n].round(2))
        seg=dict(id=h.id,peak_before=float(prior.max()),peak_after=float(current.max()),median_after=float(np.median(current)),min_after=float(current.min()),worst_x=q[n][0],worst_z=q[n][1])
        for j,face in enumerate(('front','right','back','left')):
            for case,v in [('before',prior),('after',current)]:seg[face+'_'+case]=v[j].max()
        houses.append(seg)
    for a in [np.array(before),np.array(after)]:
        print('exposure',len(a),np.percentile(a,[0,50,80,90,95,99,100]).round(3),'over 1m',sum(a>1.),'over .5m',sum(a>.5))
    with (O/'houses.csv').open('w') as z:
        w=csv.DictWriter(z,houses[0].keys());w.writeheader();w.writerows(houses)
def check_membrane():
    for k in ['GateRoad-col','SchoolEastBank-col','SchoolWestBank-col']:rsamples(model('CampusEntryGround' if k=='GateRoad-col' else 'SchoolBanks'),k)
def check_roads():
    def stat(k,q,verbose=False):
        q=np.array(q).reshape(-1,len(np.array(q)[0]))
        delta=G(q)-F(q);n=abs(delta).argmax()
        if verbose or max(abs(delta))>.001:print(k,len(q),'changed >1mm',sum(abs(delta)>.001),'max',round(float(max(abs(delta))),5),'at',q[n].round(3))
        return float(max(abs(delta)))
    g=obj('ground')
    for k in g.meshes:
        if k=='IslandGround-col':continue
        q=g.read(k);q=q[(q[:,0]<-180)&(q[:,0]>-350)&(q[:,2]>-300)&(q[:,2]<-160)]
        if len(q):stat(k,q,True)
    for st,w in zip(ss,[2.17,1.55,1.48,1.19,1.46,2.2,1.26,1.91,1.55,1.48,1.32]):
        v=np.asarray(st['points'])[:,::2]
        normal=np.diff(v,axis=0)[:,::-1]*[-1.,1.];normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
        q=np.linspace(v[:-1],v[1:],9)[:,:,:,None]+normal[None,:,:,None]*np.linspace(-w/2,w/2,9)
        stat('street'+str(st['i']),q.transpose(0,1,3,2).reshape(-1,2),True)
    for i,q in enumerate(get(A,'lower_lane')['paths']):
        q=local(np.array(q));stat('low'+str(i),np.linspace(q[:-1],q[1:],22).reshape(-1,3))
    for k in ['route','climb','branch']:stat('school_'+k,get(A,'school_grade')[k],True)
    for k,pp in paths.items():
        if not k.startswith('Sc'):continue
        q=np.vstack([np.linspace(a,b,1+int(np.ceil(np.linalg.norm(np.subtract(a,b))/.06)))[:-1] for a,b in zip(pp[:-1],pp[1:])]+[np.array(pp[-1])])
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];old=F(q); y=G(q);d=np.diff(y)/np.diff(s);du=np.diff(old)/np.diff(s);n=abs(d).argmax()
        if max(abs(d))>.43 or max(y-old)>.05:print('path',k,'rise',(y-old).max().round(3),'grade',round(max(abs(du)),2),'->',round(max(abs(d)),2),'at',q[n].round(2))
    for h in H:
        if h.id.startswith('La'):continue
        if h.steps['walk']:
            q=np.array(h.steps['walk'])
        else:q=np.array(next(i['axis'] for i in get(A,'threshold_spines') if i['id']==h.id))
        x=np.linspace(q[:-1],q[1:],55).reshape(-1,3)
        excess=G(x)-x[:,1];prior=F(x)-x[:,1]
        if max(excess)>.004 or abs((G(q)-F(q))[-1])>.001: print('check steps',h.id,'prior',round(float(max(prior)),4),'after',round(float(max(excess)),4),'toe lift',round(float(G(q[-1])-F(q[-1])),5),'worst',x[np.argmax(excess)].round(3))
if __name__=='__main__':
    resident();check_roads();check_membrane()
