"""H: re-seat only the battered lower stone skirt of Lo10/Lo13.
The old retaining mass flared by up to 1.35m below steep houses. Its lowest
corner actually came out of the ground near the foot of the road. The visible
wall and collision are changed together. Tops, landings and house envelopes stay.
Use a previously fitted (trees) model and the final terrain for the audit.
"""
from pathlib import Path
import os,sys,json,math,ast,numpy as np
from ground_sampler import GLB
from seawall_surface import Field,local
D=Path(__file__).resolve().parents[1];A=D/'assets/village'
F=Field(A,'ground SchoolBanks CampusEntryGround')
g=GLB(Path(sys.argv[1])/'LowerPoolLane.glb')
old=json.loads((A/'lower_lane.json').read_text())['plot_details']
plan=ast.parse((D/'tools/build_campus_singlegrade.py').read_text());lots=[]
for n in plan.body:
    if isinstance(n,(ast.Assign,ast.AugAssign)):
        t=n.target if isinstance(n,ast.AugAssign) else n.targets[0]
        if getattr(t,'id',None)=='lots':lots+=ast.literal_eval(n.value)
assert len(lots)==len(old)
for k in ('HamStones','HillsideLimits-colonly'):
    q=g.read(k);tri=g.read(k,'indices')
    for j in (10,13):
        x,z,w,d,deg=lots[j][:5];y=old[j]['pad'][4]
        a,b=math.cos(math.radians(deg)),math.sin(math.radians(deg))
        az=np.array([[a,b],[-b,a]])
        v=(q[:,::2].astype(float)-[x,z])@az.T
        scale=y-q[:,1].astype(float)
        spread=.069+np.clip(.115*(scale-.65),0.,1.28)
        u=np.array([w/2+.46,d/2+.44])+spread[:,None]
        near=np.abs(np.abs(v)-u)
        stones=(near.min(1)<.002)&(np.abs(v)<=u+.002).all(1)&(scale>1.9)
        assert stones.sum()>100
        # Recede below the narrow top ledge. The section stays deeper under
        # the building than its structural wall; do not push onto the alley.
        lip=.069+np.minimum(.15,np.maximum(0.,.115*(scale-.65)))
        delta=np.maximum(0.,spread-lip)
        before=local(q[stones]); vv=v[stones]*(1.-delta[stones,None]/u[stones])
        q[stones,0],q[stones,2]=(vv@az+[x,z]).T
        after=local(q[stones]);a0=before[:,1]-F(before);a1=after[:,1]-F(after)
        print(k,j,stones.sum(),'peak above soil before / after',np.max(a0).round(5),np.max(a1).round(5),'vertices above',sum(a1>.02),'min_depth',scale[stones].min())
        assert a1.max()<.03
g.save(A/'LowerPoolLane.glb')
