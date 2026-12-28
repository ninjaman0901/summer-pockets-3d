"""Consolidate input traces, camera poses and the tested layer's import.
Standalone tools for the local B study. Reads only local project data.
"""
import hashlib,json,re,math,csv
from pathlib import Path
R=Path(__file__).resolve().parents[1]
P=R/'proof/harbor-ridge'
A=R/'proof/harbor-ridge-a'
C=P/'checks'
AC=A/'checks'
def norm(a,b):return math.sqrt(sum((v-u)**2 for v,u in zip(a,b)))
def raw(name):
    text=(C/(name+'.log')).read_text()
    assert not re.search(r'^ERROR|^FAIL|^SCRIPT ERROR|^SHADER ERROR|Unhandled exception',text,re.M),name
    return text
def trace(name,mark):
    path=C/(name+'.csv')
    log=raw(name)
    ok=re.search('^'+mark+r' (\d+)/(\d+) .*?(?:movement_m|metres)=([0-9.]+)',log,re.M)
    assert ok and int(ok[1])==int(ok[2]),(name,mark)
    active=name!='withdraw'
    assert 'RIDGE_STUDY '+('active' if active else 'inactive') in log
    rows=csv.DictReader(path.open())
    first=prev=None;n=0;worst=0.;run=0.;missing=0
    for row in rows:
        tick=int(row['tick'])
        cur=tuple(float(row[k]) for k in ('x','y','z'))
        if first is None:base=tick;first=cur
        else:
            worst=max(worst,norm(prev,cur))
            run+=math.hypot(prev[0]-cur[0],prev[2]-cur[2])
        assert tick==base+n
        prev=cur;n+=1
        missing+=int(row['grounded']!='true')
    assert n>1200 and not missing and worst<.16 and norm(first,prev)<.5
    if name=='bench':
        assert norm(first,(-174.,50.4094,-12.))<.05
    else:
        assert norm(first,(40.,1.995,5.))<.05
    print('%s %s/%s: %d unbroken ticks, airborne=%d, largest step %.5f m, movement %.2f m, horizontal incl. brakes %.2f m.'%(name,ok[1],ok[2],n,missing,worst,float(ok[3]),run))
    if name in ('ridge','fast','old','withdraw'):
        k='old' if name=='withdraw' else name
        same=(AC/(k+'.csv')).read_bytes()==path.read_bytes()
        print('   A to B real input trace byte-identical:',same)
        if not same:
            l1=list(csv.DictReader(path.open()))
            l2=list(csv.DictReader((AC/(k+'.csv')).open()))
            print('   Frames',len(l1),len(l2))
            if len(l1)==len(l2):
                print('   Max displacement',max(norm([float(r[k]) for k in 'xyz'],[float(t[k]) for k in 'xyz']) for r,t in zip(l1,l2)))
for name,mark in [('ridge','RIDGE_WALK'),('fast','RIDGE_WALK'),('old','KATO_RETURN'),('links','MASSIF_LINKS'),('bench','MASSIF_BENCH'),('withdraw','KATO_RETURN')]:
    trace(name,mark)
def to_list(s):return [float(v) for v in s.split(', ')]
cap=raw('after')
assert 'RIDGE_STUDY active' in cap
captures={name:(to_list(pos),to_list(ft)) for name,pos,ft in re.findall(r'^CAPTURE (\w+) eye=\((.*?)\) forward=\((.*?)\) FOV=65.0 viewport=\(1280.0, 720.0\)',cap,re.M)}
assert len(captures)==len(json.loads((P/'after.json').read_text()))
for k in ['ridgeview','ridgepass','ridgeslot','ridgegate','ridgebench','ridgewest','old-hill']:
    log=raw('start_'+k if k!='old-hill' else k)
    if k=='old-hill':assert 'RIDGE_STUDY inactive' in log and 'actual=ridgeview' in log
    else:assert 'RIDGE_STUDY active' in log
    test=re.search(r'SETTLED_EYE \w+ resolved=(\w+) eye=\((.*?)\) forward=\((.*?)\) FOV=65.0',log)
    assert test and 'ok=true' in log
    loc,direction=captures[test[1]]
    delta=norm(loc,to_list(test[2])); error=norm(direction,to_list(test[3]))
    # The reference pair samples an exact floor ray. A live capsule (radius
    # .29, walkable normals ≥cos45°) sits higher on sloping concrete, by at
    # most r*(sec45°-1) plus the controller's .008 m landing margin.
    actual=to_list(test[2])
    assert math.hypot(actual[0]-loc[0],actual[2]-loc[2])<.002 and error<.0004
    if test[1] in ('slot','pass'):assert -.001<actual[1]-loc[1]<.29*(math.sqrt(2.)-1.)+.008
    else: assert delta<.002

    print('Entry %s -> %s: displacement from recorded camera %.5f m, direction error %.7f'%(k,test[1],delta,error))
assert 'HARBOR_PLATE failures=0' in raw('region')
assert 'Continuous old road buffers tested:' in raw('verify')
print('All input, startup, projection, ground and clearance checks passed.')

