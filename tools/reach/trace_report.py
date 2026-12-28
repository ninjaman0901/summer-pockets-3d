#!/usr/bin/env python3
"""Read N proof/reach/logs walk traces; print a side-by-side distance report.
Usage: python3 -B trace_report.py path/to/logs [baseline evening morning supper]
Writes only to stdout. Does not load the world, plans, controls or geometry.
"""
import sys,csv,re,math
from pathlib import Path
if len(sys.argv)<2:raise SystemExit(__doc__)
path=Path(sys.argv[1]);sources=sys.argv[2:] or ['baseline','evening','morning','supper']
print('## 末户门槛经林岔至洞口、舷梯、船长室：连续走测\n')
print('口径：①引擎分段移动为驱动器记录的水平里程，便于与旧版对照。②逐帧水平和③逐帧三维均从首个已保存的物理帧起累加，含刹停、转身与回摆，三维另计坡面起伏。首次输入至首条记录之间的位移未补算。全部为米。不是用路标间直线估距。')
print('“折返合计”把整段实测去程与回程取同端点相加；途中没有另起点重置角色。原标签 camp 终点是洞口，不是宿营；只有包含 turn into camp 的测次实际探访双帐和小塘。')
for source in sources:
    raw=(path/(source+'.log')).read_text()
    found=re.findall(r"^J_STEP (.+?) ticks=(\d+)-(\d+) movement_m=([0-9.]+) position=\((.+?)\) lost=(\d+)",raw,re.M)
    end=re.search(r'^J_HILL_(.+?) (\d+)/(\d+) legs=(\d+) ticks=(\d+) movement_m=([0-9.]+).*?airborne=(\d+).*?overhead=(\d+)',raw,re.M)
    if not end or end[2]!=end[3] or int(end[7]) or int(end[8]) or int(end[4])!=len(found):raise SystemExit('Incomplete or failed walk: '+source)
    with (path/(source+'.csv')).open() as f:
        data=list(csv.DictReader(f))
    assert int(end[5])==len(data)==int(found[-1][2])
    base=int(data[0]['tick'])
    xyz=[];cum=[];steps=[]
    for j,r in enumerate(data):
        assert int(r['tick'])==base+j and r['grounded']=='true'
        p=tuple(float(r[k]) for k in 'xyz')
        if j==0: xz=d3=0.
        else:
            xz+=math.dist(p[::2],xyz[-1][::2]);step=math.dist(p,xyz[-1]);d3+=step;steps.append(step)
        xyz.append(p);cum.append((xz,d3))
    assert max(steps)<.16
    at={};drive=0.;tick=0
    for label,start,stop,delta,point,lost in found:
        assert int(start)==tick and int(lost)==0
        tick=int(stop);drive+=float(delta)
        assert math.dist(tuple(map(float,point.split(','))),xyz[tick-1])<.0003,(source,label,tick,point,xyz[tick-1])
        at[label]=(drive,*cum[tick-1])
    assert abs(drive-float(end[6]))<.0001
    def diff(a,b):return tuple(x-y for x,y in zip(a,b))
    def show(d):return ' / '.join(f'{x:.2f}' for x in d)
    full=(drive,xz,d3)
    print(f'\n### {source} · {end[1]} · {end[2]}/{end[3]} · {tick} 帧全部着地\n')
    print('|实测区间|去程 ①/②/③|回程 ①/②/③|折返合计 ①/②/③|')
    print('|:---|---:|---:|---:|')
    points=[('末户→林岔','uphill among trees','mid-slope opening return'),('末户→洞口','leave camp to portal' if 'turn into camp' in at else 'camp','tunnel return'),
            ('末户→出洞','tunnel','gangway return'),('末户→舷梯上船','gangway',"captain's door return"),('末户→船长室',"captain's door","captain's door")]
    for title,key,rev in points:
        to=at[key];back=diff(full,at[rev])
        print(f'|{title}|{show(to)}|{show(back)}|{show([x+y for x,y in zip(to,back)])}|')
    to=diff(at[points[1][1]],at[points[0][1]])
    back=diff(at[points[0][2]],at[points[1][2]])
    print(f'|林岔→洞口|{show(to)}|{show(back)}|{show([x+y for x,y in zip(to,back)])}|')
    if 'turn into camp' in at:
        print('\n此组去程先到营地，穿林涉水返回旧轨，之后才去洞、船长室；回程沿主路直返。')

