"""Post-process normal controller captures; no movement or geometry changes.
Measure the XZ distance from every sampled off-path step to the *four*
planned reference polylines, not simply to the nearest exported vertex.
"""
import re,os,sys,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'assets/village'
proof=ROOT/'proof/breathing'
q=json.loads((p/'west_headland_routes.json').read_text())
trees=json.loads((p/'west_fruit_roots.json').read_text())['roots']
a=np.concatenate([np.array(t['points'])[:-1,::2] for t in q['routes'].values()])
b=np.concatenate([np.array(t['points'])[1:,::2] for t in q['routes'].values()])
d=b-a
dd=np.maximum((d*d).sum(1),1.e-13)
def cross(x):
    answer=[]
    # 2-D distances are sufficient for the walking record; water and
    # unrelated lines outside these four are intentionally not considered.
    for i in range(0,len(x),128):
        e=x[i:i+128,None,:]-a
        u=np.clip(np.einsum('ijk,jk->ij',e,d)/dd,0,1)
        v=e-u[...,None]*d
        answer.extend(np.sqrt(np.einsum('ijk,ijk->ij',v,v).min(axis=1)).tolist())
    return np.array(answer)
def inspect(path):
    stem=path.with_suffix('')
    log=path.read_text()
    assert 'FAIL' not in log and 'ERROR' not in log and 'I_EIGHT_DOORS_WEST_LAND' in log
    arr=np.genfromtxt(stem.with_suffix('.csv'),delimiter=',',skip_header=1,usecols=(1,2,3))
    assert len(arr)==int(re.search(r' ticks=(\d+) movement_m=',log).group(1))
    assert all(q.endswith(',true') for q in stem.with_suffix('.csv').read_text().splitlines()[1:])
    phases={}
    for name,m,u,v,air in re.findall(r'I_PHASE (.+?) m=([\d.]+) ticks=(\d+)\.\.(\d+) air=(\d+)',log):
        if not (name.endswith('_loop') or 'sand' in name or 'orchard approach' in name or 'beach' in name or 'door' in name): continue
        assert not int(air)
        pts=arr[int(u):int(v)]
        xy=pts[:,::2]
        phases[name]={'nominal_steered_xz_m':round(float(m),3),'frames':int(v)-int(u),'peak_y_m':round(float(pts[:,1].max()),3)}
        if name.endswith('_loop'):
            closest=1e5
            for t in trees:
                a1,b1,r=t['capsule']
                c=np.array(a1)[::2]
                k=np.array(b1)[::2]-c
                to_tree=xy-c
                tc=np.clip((to_tree@k)/max(1.e-9,k@k),0,1)
                margin=np.linalg.norm(to_tree-tc[:,None]*k,axis=1).min()-r-.29
                closest=min(closest,float(margin))
            phases[name]['min_2d_net_m_to_projected_tree_collider']=round(closest,3)
            assert closest>1.3
        if name=='free_loop':
            step=np.linalg.norm(np.diff(xy,axis=0),axis=1)
            err=cross(xy)
            off=float(step[(err[1:]>=3.) & (err[:-1]>=3.)].sum())
            assert off>99.
            phases[name].update(more_than_3m_from_any_of_four_m=round(off,3),max_m_off_four=round(float(err.max()),3))
            print(stem.name,'off-path %.2fm, max departure %.2fm'%(off,err.max()),file=sys.stderr)
    return {'trace':stem.name,'label':'CSV: normal player, no resampling; path distances are XZ, meters. Four lines = reference ridge, east and west returns, and crossing. No extra pavement. Net trunk distance debits avatar radius 0.29 m.','frames_grounded':len(arr),'phases':phases}
if __name__=='__main__':
    paths=[Path(x) for x in sys.argv[1:]] or [proof/'logs'/(x+'.log') for x in ['doors-land','doors-land-fast','back-land','back-land-fast']]
    print(json.dumps([inspect(f) for f in paths],ensure_ascii=False,indent=1))

