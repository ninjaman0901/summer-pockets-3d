import sys,os,ast,json,numpy as np
from pathlib import Path
P=Path(os.environ.get('H_SOURCE',os.getcwd())).resolve(strict=True)
sys.path.insert(0,str(P/'tools'));A=P/'assets/village'
O=Path(os.environ.get('H_OUT',os.environ['W'])).resolve();assert Path('/tmp') in O.parents;O.mkdir(parents=True,exist_ok=True)
from math import sin,cos,pi,radians,hypot,ceil,atan2
from seawall_surface import Field,local,inverse,get
from ground_sampler import GLB
def obj(k):return GLB(A/(k+'.glb'))
def read(k):return json.loads(Path(k).read_text())
src=ast.parse((P/'tools/build_house_settlement.py').read_text())
nodes=[n for n in src.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('House','positions')]
exec(compile(ast.Module(nodes,type_ignores=[]),'survey','exec'),globals())
src=ast.parse((P/'tools/island_floors.py').read_text())
nodes=[n for n in src.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ('rows','distance','sat')]
exec(compile(ast.Module(nodes,type_ignores=[]),'survey','exec'),globals())
src=ast.parse((P/'tools/build_house_settlement.py').read_text())
F=Field(A,'ground SchoolBanks CampusEntryGround LaneGrade ShopGround')
H=list(rows(F))
settled={r['id']:r for r in get(A,'settled')}
for h in H:
    h.y=h.world(0,0)[1]+h.embeds[0][2]
    h.steps=settled[h.id]
def rim(h,n=401,out=0.):
    a,b=h.hw+out
    u=np.linspace(-1,1,n)
    pts=np.array([np.c_[u*a,np.full(n,b)],np.c_[np.full(n,a),-u*b],np.c_[-u*a,np.full(n,-b)],np.c_[np.full(n,-a),u*b]])
    return pts@h.ax+h.cent
if __name__=='__main__':
    print('id coord x z yaw target peak unfilled stone: front,right,rear,left median lowest exposure steps labels')
    for h in H:
        m=settled[h.id]
        x= rim(h);y,j=F(x,True);gap=h.y-y
        print(h.id,'%7.1f %7.1f %4d %5.2f'%(*h.cent,h.yawdeg,h.y),' '.join('%5.2f'%q for q in gap.max(axis=1)),' ; %5.2f %5.2f %2d'%(np.median(gap),gap.min(),len(m['walk']) or m['old_treads']),' '.join(F.n[i] for i in np.unique(j)))
