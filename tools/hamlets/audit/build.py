#!/usr/bin/env python3
"""Read an authored street network and produce QA itineraries. No game start, game tree writes, editor or terrain edits.
Coordinates must be in world XYZ metres. Automatic joins require a shared vertex (or a terminal projecting to a segment at grade).
"""
import argparse,collections as c,heapq,itertools,json,math,sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
def load(p):return json.loads(Path(p).read_text())
def store(p,d):
    assert HERE in p.resolve().parents, 'QA output must stay under '+str(HERE)
    p.write_text(json.dumps(d,ensure_ascii=False,allow_nan=False,indent=2 if p.name.endswith('report.json') else None)+'\n')
def xyz(v):return np.round(v,5).tolist()
def norm(v):return np.linalg.norm(v,axis=-1)
def xz(v):return np.asarray(v)[...,[0,2]]
def ds(p,q):return float(norm(xz(p)-xz(q)))
def st(p):return np.r_[0.,norm(np.diff(xz(p),axis=0)).cumsum()]
def line(name,value):
    q=np.asarray(value,float)
    if q.ndim!=2 or q.shape[1]!=3 or not np.isfinite(q).all():raise ValueError(name+' not a finite array of world xyz points')
    q=q[np.r_[True,norm(np.diff(xz(q),axis=0))>1.e-7]]
    if len(q)<2:raise ValueError(name+' needs at least two distinct horizontal positions')
    return q
def grade(v):
    # Profile is survey only, not capsule physics. Compute absolute rises over rolling 1 and 4 horizontal metre intervals.
    v=np.asarray(v);s=st(v);o={'xz_m':round(float(s[-1]),3),'first':xyz(v[0]),'last':xyz(v[-1]),'y_minmax':xyz([v[:,1].min(),v[:,1].max()])}
    for k in (1,4):
        if s[-1]<k:continue
        a=np.linspace(0,s[-1]-k,max(2,int(s[-1]*10)))
        dy=np.interp(a+k,s,v[:,1])-np.interp(a,s,v[:,1]);u=np.abs(dy)/k
        o[str(k)+'m']={'p95_pct':round(float(np.percentile(u,95))*100,2),'max_pct':round(float(u.max())*100,2),'max_degrees':round(math.degrees(math.atan(float(u.max()))),2),'at':xyz([np.interp(a[int(u.argmax())],s,w)for w in v.T])}
    return o

class Net:
    def __init__(self,roads,snap,yd):
        self.lines={name:line(name,p) for name,p in roads.items()}
        self.parent=[];self.pts=[];self.events={};self.snap=snap;self.yd=yd
        self.marks={};self.joins=[];self.approaches={}
        # Each line keeps its raw vertices independent of display metadata.
        for name,p in self.lines.items():self.events[name]=[(float(i),self.node(v)) for i,v in enumerate(p)]
        self.ids={n:[v for i,v in ee]for n,ee in self.events.items()}
        for name,q in self.lines.items():
            if ds(q[0],q[-1])<=snap and abs(q[0,1]-q[-1,1])<=yd:self.union(self.ids[name][0],self.ids[name][-1])
        # Match actual, same-level samples. This never invents a long connector based on XZ alone.
        cells=c.defaultdict(list)
        for n,pp in self.lines.items():
            for i,v in enumerate(pp):
                a,b=(math.floor(v[j]/snap)for j in (0,2))
                choices={}
                for aa in range(a-1,a+2):
                    for bb in range(b-1,b+2):
                        for m,j,w in cells[(aa,bb)]:
                            if n==m or abs(v[1]-w[1])>yd:continue
                            dist=math.hypot(v[0]-w[0],v[2]-w[2])
                            if dist<=snap and (m not in choices or dist<choices[m][0]):choices[m]=(dist,j)
                for m,(dist,j)in choices.items():
                    self.union(self.ids[n][i],self.ids[m][j])
                cells[(a,b)].append((n,i,v))
        # An endpoint or a T intersection can fall between two adjacent samples.
        for n,pp in self.lines.items():
            for i in (0,-1):
                for m in self.lines:
                    if m==n:continue
                    r=self.near(pp[i],m)
                    if r and r[0]<=snap:
                        d,_,u,q=r
                        self.union(self.ids[n][i],self.insert(m,u,q))
                        self.joins.append(dict(a=n,b=m,at=xyz(q),gap=round(d,4)))
    def atgrade_crossings(self):
        # Optional: split true segment crossings only when that interpretation
        # matches the author's intent. Different elevations remain disjoint.
        def cross(u,v):return u[...,0]*v[...,1]-u[...,1]*v[...,0]
        for n,m in itertools.combinations(self.lines,2):
            a,b=self.lines[n],self.lines[m]
            c=xz(a);d=xz(b)
            if (c.min(0)>d.max(0)).any()or(d.min(0)>c.max(0)).any():continue
            v=np.diff(d,axis=0)
            for i,u in enumerate(np.diff(c,axis=0)):
                den=cross(u,v);w=d[:-1]-c[i]
                nonparallel=abs(den)>1.e-10;den=np.where(nonparallel,den,1.)
                t=cross(w,v)/den;r=cross(w,u)/den
                for j in np.flatnonzero(nonparallel&(t>1.e-6)&(t<1.-1.e-6)&(r>1.e-6)&(r<1.-1.e-6)):
                    x=a[i]+(a[i+1]-a[i])*t[j];y=b[j]+(b[j+1]-b[j])*r[j]
                    if abs(x[1]-y[1])>self.yd:continue
                    self.union(self.insert(n,i+t[j],x),self.insert(m,j+r[j],y))
                    self.joins.append(dict(a=n,b=m,at=xyz(x),gap=0.,method='at-grade crossing'))
    def node(self,p):
        i=len(self.parent);self.parent.append(i);self.pts.append(np.array(p,float));return i
    def root(self,i):
        while self.parent[i]!=i:
            self.parent[i]=self.parent[self.parent[i]];i=self.parent[i]
        return i
    def union(self,i,j):
        a=self.root(i);b=self.root(j)
        if a!=b:self.parent[max(a,b)]=min(a,b)
    def near(self,p,name=None):
        best=None
        for n in ([name] if name is not None else self.lines):
            q=self.lines[n];d=q[1:]-q[:-1];r=np.clip(np.sum(xz(d)*xz(p-q[:-1]),axis=1)/np.sum(xz(d)**2,axis=1),0.,1.)
            hit=q[:-1]+d*r[:,None];dist=norm(xz(hit-p));dist[abs(hit[:,1]-p[1])>self.yd]=np.inf
            i=int(np.argmin(dist))
            if np.isfinite(dist[i]) and (best is None or best[0]>dist[i]):best=(float(dist[i]),n,float(i+r[i]),hit[i])
        return best
    def insert(self,n,u,q):
        if abs(round(u)-u)<1e-5:return self.ids[n][int(round(u))]
        j=self.node(q);self.events[n].append((u,j));return j
    def pin(self,k,p,tol):
        v=self.near(p)
        if not v or v[0]>tol:
            raise ValueError('%s not attached at grade: %s. Closest: %s. Add the missing connection in streets, do not bridge disconnected streets via a QA teleport.'%(k,xyz(p),str(v)))
        d,n,u,q=v
        self.marks[k]=self.insert(n,u,q)
        self.approaches[k]=dict(road=n,at=xyz(q),gap_m=round(d,4),dy_m=round(float(q[1]-p[1]),4))
    def finish(self):
        # Two named routes can have a common prefix. Mirror a door station on the shared
        # segment so it does not create a second, parallel edge and a fictitious fork.
        shared=c.defaultdict(list)
        for n,ii in self.ids.items():
            for t,(a,b)in enumerate(zip(ii,ii[1:])):
                a=self.root(a);b=self.root(b)
                if a!=b:shared[tuple(sorted((a,b)))].append((n,t,a,b))
        originals={n:list(v)for n,v in self.events.items()}
        for edges in shared.values():
            if len(edges)<2:continue
            sub=[]
            for n,t,a,b in edges:
                sub.extend(((f-t if a<b else 1+t-f),j)for f,j in originals[n]if t<f<t+1.)
            for n,t,a,b in edges:
                self.events[n].extend((t+(r if a<b else 1-r),j)for r,j in sub)
        # Merge very close events on the same segment, not unrelated streets.
        for n,ee in self.events.items():
            ee.sort()
            for (u,i),(v,j)in zip(ee,ee[1:]):
                if ds(self.pts[i],self.pts[j])<.018 and abs(self.pts[i][1]-self.pts[j][1])<.025:self.union(i,j)
        self.adj=c.defaultdict(dict);self.who=c.defaultdict(set)
        for n,ee in self.events.items():
            ids=[self.root(i)for _,i in ee]
            for i in ids:self.who[i].add(n)
            for i,j in zip(ids,ids[1:]):
                if i==j:continue
                r=ds(self.pts[i],self.pts[j])
                if r<1e-7:raise ValueError(n+' has a vertical or overlapping edge at '+str(xyz(self.pts[i])))
                self.adj[i][j]=self.adj[j][i]=r
        self.marks={k:self.root(i)for k,i in self.marks.items()}
        self.start=self.marks['@entrance']
        vis={self.start};todo=[self.start]
        while todo:
            for j in self.adj[todo.pop()]:
                if j not in vis:todo.append(j);vis.add(j)
        missing=set(self.adj)-vis
        if missing:
            # Nearest endpoints are diagnostics only, not automatic joins.
            reachable=np.array([self.pts[i]for i in vis]);a=list(vis);groups=[]
            while missing:
                todo=[missing.pop()];part=set(todo)
                while todo:
                    for j in self.adj[todo.pop()]:
                        if j in missing:todo.append(j);missing.remove(j);part.add(j)
                best=(float('inf'),0,0)
                for i in part:
                    d=norm(reachable-self.pts[i]);j=int(d.argmin())
                    if d[j]<best[0]:best=(float(d[j]),i,a[j])
                dist,i,j=best
                groups.append(dict(roads=sorted(set.union(*(self.who[h]for h in part))),gap3d=round(dist,3),end=xyz(self.pts[i]),to=xyz(self.pts[j])))
            raise ValueError('Disconnected street component(s) from ingress:\n'+json.dumps(groups,ensure_ascii=False,indent=1))
        self.length=sum(sum(ad.values())for ad in self.adj.values())*.5
        if not self.length or any(v not in vis for v in self.marks.values()):
            raise ValueError('An endpoint resolved to an isolated node; supply at least one nonzero path.')
    def euler(self):
        # Traverse every authored street *in both directions*. No shortcuts through private yards.
        remaining={k:set(ad) for k,ad in self.adj.items()};stack=[self.start];out=[]
        while stack:
            i=stack[-1]
            if not remaining[i]:out.append(stack.pop());continue
            def rank(j):
                if len(stack)==1:return (0,0,-j)
                h=stack[-2];u=xz(self.pts[i]-self.pts[h]);v=xz(self.pts[j]-self.pts[i])
                return (j!=h,float(np.dot(u,v)/(norm(u)*norm(v))),-j)
            j=max(remaining[i],key=rank)
            remaining[i].remove(j);stack.append(j)
        out.reverse()
        assert out[0]==out[-1]==self.start and set(zip(out,out[1:]))=={(i,j) for i,ad in self.adj.items()for j in ad}
        return out
    def closest(self,i,targets):
        heap=[(0.,i)];dist={i:0.};prev={}
        while heap:
            cost,j=heapq.heappop(heap)
            if cost>dist[j]:continue
            if j in targets:
                path=[j]
                while path[-1]!=i:path.append(prev[path[-1]])
                return path[::-1]
            for u,w in self.adj[j].items():
                if cost+w<dist.get(u,math.inf):
                    dist[u]=cost+w;prev[u]=j;heapq.heappush(heap,(cost+w,u))
        raise ValueError('Destination unreachable')

def backwards(steps):return [[name+' back',p[::-1]] for name,p in steps[::-1]]
def combined(*paths):
    pts=[]
    for path in paths:
        for p in path:
            if not pts or np.linalg.norm(np.subtract(p,pts[-1]))>.005:pts.append(p)
    return np.asarray(pts,float)
def cutline(net,path):
    # Keep legs substantial so eleven real brake frames at each turn do not dominate the total door-to-door distance.
    arr=[];u=0;dist=0
    for t in range(1,len(path)):
        a,b=path[t-1:t+1];dist+=net.adj[a][b]
        if (dist>24 and len(net.adj[b])!=2)or dist>78 or t==len(path)-1:
            ids=path[u:t+1];roads=sorted(set.union(*(net.who[j]for j in ids)))
            arr.append(['streets %02d '%(len(arr)+1)+' / '.join(roads[:4]),xyz([net.pts[j]for j in ids])])
            u=t;dist=0
    if len(arr)>1 and st(arr[-1][1])[-1]<9:
        n,p=arr.pop();arr[-1][1]+=p[1:]
    return arr
def yards(net,doors):
    # Greedy visit order; order is irrelevant to construction and all streets have a separate doubled-edge test.
    left=set(doors);out=[];pos=net.start;prev=[]
    while left:
        walk=net.closest(pos,{net.marks[d]for d in left});pos=walk[-1]
        k=min(d for d in left if net.marks[d]==pos);left.remove(k)
        q=combined(prev,[net.pts[j]for j in walk],doors[k])
        out.append(['front '+k,xyz(q)])
        prev=doors[k][::-1]
    walk=net.closest(pos,{net.start})
    out.append(['last front to ingress',xyz(combined(prev,[net.pts[j]for j in walk]))])
    return out
def group(k):
    if k.startswith('Lo'):return 'high'
    if k.startswith('Sc') and k[2:].isdigit():return 'west' if int(k[2:])<21 else 'east'
    return 'other'
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',nargs='?',type=Path,default=Path.cwd())
    ap.add_argument('--data',type=Path,help='directory with streets.json and optional doors.json; by default ROOT/proof/hamlets/measure')
    ap.add_argument('--out',type=Path,default=HERE/'jobs')
    ap.add_argument('--snap',type=float,default=.155,help='maximum xz street-to-street join in m; never creates a long connector')
    ap.add_argument('--vertical',type=float,default=.225,help='maximum vertical difference at projected joins in m')
    ap.add_argument('--door-snap',type=float,default=.23)
    ap.add_argument('--cross',action='store_true',help='also connect true in-segment at-grade XZ crossings; only for explicitly connected crossings')
    ap.add_argument('--entry',choices=('auto','middle','pool'),default='auto')
    ap.add_argument('--require46',action='store_true')
    ap.add_argument('--no-doors',action='store_true')
    ap.add_argument('--only',help='comma-separated door names for a rapid subtest; do not claim full coverage')
    args=ap.parse_args()
    root=args.root.resolve();data=args.data or root/'proof/hamlets/measure';out=args.out.resolve()
    assert HERE in out.parents,'output must be below '+str(HERE)
    roads=load(data/'streets.json')
    paths={} if args.no_doors or not (data/'doors.json').is_file() else load(data/'doors.json')
    if args.only:paths={name:paths[name]for name in args.only.split(',')}
    doors={k:line(k,v) for k,v in paths.items()}
    expected={f'Lo{i:02d}'for i in range(14)}|{f'Sc{i:02d}' for i in range(32)}
    if args.require46 and set(doors)!=expected:raise ValueError('Door inventory mismatch: '+str(sorted(set(doors)^expected)))
    j=load(root/'tests/hillside_pierschool.json')
    assert 'pool' in j[3][0] and 'middle' in j[4][0],'Need J gate/pool/middle survey [3:5]'
    bend=np.array(j[3][1]);high=np.array(j[4][1]);pool=bend[-1];middle=high[-1]
    net=Net(roads,args.snap,args.vertical)
    if args.cross:net.atgrade_crossings()
    ingress=args.entry
    if ingress=='auto':
        near=net.near(pool)
        ingress='pool' if near and near[0]<.31 else 'middle'
    pivot=pool if ingress=='pool' else middle
    net.pin('@entrance',pivot,.31)
    for k,p in doors.items():net.pin(k,p[0],args.door_snap)
    net.finish()
    # gateexit is the actual in-court spawn, distinct from schoolgate and pooldescent.
    inner=[[-288.65,26.40848,-163.65],[-288.65,26.40848,-164.47],[-288.65,26.40848,-165.25],[-288.65,26.4,-166.0],[-288.65,26.33,-167.04]]
    gate=[['gate to pool',xyz(combined(inner,bend))]]
    highleg=[] if ingress=='pool' else [['pool to high',xyz(high)]]
    gate+=highleg
    pier=j[:4]+highleg
    rounds=cutline(net,net.euler())
    plans={'kround':gate+rounds+backwards(gate),'kpool':highleg+rounds+backwards(highleg),'kpier':pier+rounds+backwards(pier)}
    if ingress=='middle':plans['kcore']=rounds
    if doors:
        tour=yards(net,doors)
        plans['kyards']=gate+tour+backwards(gate)
        plans['kfronts']=highleg+tour+backwards(highleg)
    report={'entry':ingress,'total_unique_xz_m':round(net.length,3),
       'roads':{k:grade(p)for k,p in net.lines.items()},'approach_snaps':net.approaches,'joined_ends':net.joins,
       'doors_by_area':dict(c.Counter(group(k)for k in doors)),'missing':sorted(expected-set(doors)),
       'terminals':[xyz(net.pts[i])for i,h in net.adj.items()if len(h)==1],
       'junctions':[dict(at=xyz(net.pts[i]),arms=len(h),roads=sorted(net.who[i]))for i,h in net.adj.items()if len(h)>2],
       'plans':{}}
    tests=out/'tests';tests.mkdir(parents=True,exist_ok=True)
    for key,plan in plans.items():
        if len(plan)<2:
            name,p=plan[0];m=len(p)//2;plan=[[name+' a',p[:m+1]],[name+' b',p[m:]]]
        gaps=[float(norm(np.subtract(v[-1],w[0])))for (_,v),(_,w)in zip(plan,plan[1:]+plan[:1])]
        if max(gaps)>.39:raise ValueError('unexpected plan break '+key+' '+str(max(gaps)))
        total=sum(st(p)[-1]for n,p in plan)
        report['plans'][key]={'xz_m':round(float(total),3),'legs':len(plan),'largest_join_m':round(max(gaps),4),'first':plan[0][1][0],'last':plan[-1][1][-1]}
        store(tests/('hillside_'+key+'.json'),plan)
    store(out/'network_report.json',report)
    print('Authored streets=%d, unique XZ=%.1fm, %d junctions, %d dead ends, ingress=%s'%(len(roads),net.length,len(report['junctions']),len(report['terminals']),ingress))
    print('Door inventory',report['doors_by_area'],'missing',len(report['missing']))
    for k,d in report['plans'].items():print(k,round(d['xz_m'],1),'m',d['legs'],'legs, max join',d['largest_join_m'])
    print('QA data only:',out)
if __name__=='__main__':main()
