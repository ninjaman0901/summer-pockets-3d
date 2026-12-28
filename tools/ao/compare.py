"""Run from a preview project folder: OPENBLAS_NUM_THREADS=1 python -B /tmp/aoM-hill/compare.py.
See explore.py, which reads only indexed -col surfaces from ground, HarborRidgeStudy, MountainTrail.
Measurements are of the terrain alone, not props, game-walk clearance, or visual asset placement.
"""
from explore import *
def component(mask, seed):
    b=np.zeros_like(mask)
    if not mask[seed]: return b
    m=np.pad(mask,1,constant_values=False)
    w=m.shape[1];m=m.ravel();k=(seed[0]+1)*w+seed[1]+1;m[k]=False
    q=[k]
    for i in q:
        for j in (i-1,i+1,i-w,i+w):
            if m[j]:m[j]=False;q.append(j)
    return mask & ~m.reshape(mask.shape[0]+2,w)[1:-1,1:-1]
def strip(m,k):
    return np.int64(np.cumprod(m[k:]).sum()+np.cumprod(m[:k][::-1]).sum()) if m[k] else 0
def profile(name,region,c,top=None,s=.25):
    x,z,y,idx=grid(*region,s)
    anchor=np.unravel_index(np.argmin((x-c[0])**2+(z-c[1])**2),x.shape)
    high=np.unravel_index(y.argmax(),y.shape)
    if top is None:top=y[high]
    slope=np.hypot(*np.gradient(y,s))
    print(name,'high x y z:',x[high],y[high],z[high], 'anchor:',x[anchor],y[anchor],z[anchor], 'slope(%)',round(slope[anchor]*100,1))
    print('dy   grade_limit% | area_m2  bbox_xz    at_anchor_xz  grade_p50 p90%  extent_xz')
    for h,g in [(2,9999),(5,9999),(8,9999),(12,9999),(16,9999),(8,50),(8,40),(5,30),(5,25),(5,20),(5,15),(5,10)]:
        m=component((y>=top-h-1e-5)&(slope<=g*.01),anchor)
        if not m.any(): print(h,g,'no entry'); continue
        r,t=anchor
        print('%2d %5d | %7.1f   %5.1fx%4.1f  %5.1fx%4.1f   %4.1f %4.1f    [%6.1f,%6.1f] [%6.1f,%6.1f]'%(h,g,m.sum()*s*s,np.ptp(x[m])+s,np.ptp(z[m])+s,strip(m[r,:],t)*s,strip(m[:,t],r)*s,*np.percentile(slope[m]*100,[50,90]),x[m].min(),x[m].max(),z[m].min(),z[m].max()))
    for d in [5,10,15,20,25,30,35]:
        radii=np.arange(0,360,45)*np.pi/180
        sample=f(np.stack([c[0]+d*np.cos(radii),c[1]+d*np.sin(radii)],-1))
        print(f'@{d}m degrees from +X toward +Z:',np.round(sample,1))
if __name__=='__main__':
    profile('Kato',(-155,25,-180,-40),(-80,-116))
    import json
    trees=json.loads((A/'mountain_grove.json').read_text())['trees']
    old=next((t['p'] for t in trees if t['id']=='OldCrown'),[-103,46,118.3])
    ax,ay,az=(map(float,sys.argv[1:4]) if len(sys.argv)>1 else old)
    profile('Ao',(int(ax)-92,int(ax)+92,int(az)-76,int(az)+76),(ax,az),ay)
