from build_landing_yards import *
from kato_grade import TIERS
def frames():
    touch=dict(read(DST/'dock_entries.json'))
    for i,(x,y,z,w,d,h) in enumerate(dock[:30]):
        j=next(j for j,b in enumerate([7,14,20,26,30]) if i<b)
        line=np.array(TIERS[j][::-1])
        a=x+d*.5+.96
        choices=[]
        for zz in (z-1.34,z+1.34):
            l=float(np.interp(zz,line[:,1],line[:,2]))
            gap=float(np.interp(zz,line[:,1],line[:,0]))-a
            delta=y+.115-l
            choices.append((abs(delta-.26)+max(0,-delta)*1.4,zz,l,gap,delta))
        _,zz,l,gap,delta=min(choices)
        if i==1:zz=z
        if i==24:zz=z+1.34
        yield i,touch.get(i,[[a+gap,l,zz],[a-.109,y+.115,zz]]),[a-.684,y+.115,zz]
def make():
    fil={}
    for row in get(A,'settled'):
        if row['replaced']:
            path=row['walk']
            if row['id']=='Sc02':path=path+[[-287.2,4.45,-218.01]]
            fil[row['id']]=path[::-1]
    for row in get(A,'threshold_spines'):
        fil[row['id']]=row['axis'][::-1]
    for i,up,bot,g in get(A,'kato_doors'):fil['Kt%02d'%i]=[bot,up]
    for i,r in enumerate(get(A,'paddy_entry')):fil['Fd%02d'%i]=r['approach'][:2]+[np.mean(r['approach'][1:],axis=0).tolist()]
    for i,track,_ in frames():fil['Dk%02d'%i]=track
    assert len(fil)==116
    dump(C/'stoops.json',fil)
if __name__=='__main__':make()
