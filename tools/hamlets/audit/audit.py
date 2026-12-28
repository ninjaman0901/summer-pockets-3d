#!/usr/bin/env python3
"""Verify a saved drive from verify_hillside or a child opening the school gate.
Run from the finished K: python -B /tmp/kscan_qa/audit.py gate-walk gate-reverse yards --require46
--proof may be an absolute or relative directory containing logs/*.csv and logs/*.log.
Output goes only to the private QA directory or stdout. No game launch.
"""
import argparse,collections as c,csv,json,re,sys
import numpy as np
from pathlib import Path
from build import HERE,load,store,norm,xz,xyz,st,group
summ=re.compile(r'^J_HILL_([A-Z0-9_]+)_(WALK|RUN) (\d+)/(\d+) (.+)$',re.M)
fstep=re.compile(r'^J_STEP (.+?) ticks=(\d+)-(\d+) movement_m=([\d.eE+-]+) position=\(([^)]+)\) lost=(\d+)',re.M)
bad=re.compile(r'^(?:FAIL\b|ERROR\b|SCRIPT ERROR|WARNING\b|BREAK\b|ROUTE BLOCKED\b|CONTACT\b|FATAL\b|BODY\b)',re.M)
def check(ok,msg):
    if not ok:raise ValueError(msg)
def trace(f):
    with f.open(newline='') as fp:
        reader=csv.reader(fp);head=next(reader)
        check(head[:5]==['tick','x','y','z','grounded'],'unexpected CSV header')
        rows=list(reader)
        check(len(rows)>2 and all(len(r)==len(head)for r in rows),'incomplete trace')
        ticks=np.array([int(row[0])for row in rows],int)
        p=np.array([row[1:4]for row in rows],float)
        check(np.all(np.diff(ticks)==1)and np.isfinite(p).all(),'bad or missing physics frame(s)')
        check(all(row[4]=='true'for row in rows),'not grounded')
        for j,k in enumerate(head):
            if k in ('reset','teleported','flight','flying','reposition','wet'):check(all(r[j]in('false','0')for r in rows),'flag '+k)
            if k in ('player_id','scene','scene_id','world_id'):check(len({row[j]for row in rows})==1,'changed '+k)
        return ticks,p
def stride(r):
    d=np.diff(r,axis=0);ds=norm(xz(d));s3=norm(d)
    return {'xyz_m':round(float(s3.sum()),5),'xz_m':round(float(ds.sum()),5),'return_m':round(float(norm(r[0]-r[-1])),5),
       'max_step_m':round(float(s3.max()),7),'max_dy_m':round(float(abs(d[:,1]).max()),6),
       'max_idle_ticks':int(np.diff(np.r_[-1,np.flatnonzero(ds>1.e-6),len(ds)]).max()-1),'min_y':round(float(r[:,1].min()),4),'max_y':round(float(r[:,1].max()),4)}
def main(stem,args):
    P=args.root;proof=args.proof or P/'proof/hamlets';L=proof/'logs'
    text=(L/(stem+'.log')).read_text()
    err=bad.search(text)
    check(not err,'bad line in run log: '+(text[err.start():err.start()+200] if err else ''))
    check(text.count('Godot Engine v4.4.1.')==1 and text.count('PORT4_ROADSIDE_READY')==1,'not one production world')
    for piece in ('PASS grounded arrival','PASS return to first point on foot','PASS controller grounded across drive, turns and braking',
        'PASS vertical actor clearance queries are enabled','PASS no study collision or overhead'):
        check(piece in text,'missing '+piece)
    summaries=summ.findall(text);check(len(summaries)==1,'missing or duplicate J_HILL status')
    job,mode,passed,total,attrs=summaries[0];job=job.lower();fields=dict(re.findall(r'(\w+)=([\d.eE+-]+)(?:\s|$)',attrs))
    check(passed==total and int(total)>3,'failed assertion count')
    check(all(int(fields[k])==0 for k in ('airborne','study_hits','overhead')) and int(fields['rays'])>5,'airborne/overhead/clearance error')
    t,p=trace(L/(stem+'.csv'));metrics=stride(p)
    check(len(p)==int(fields['ticks']),'trace length != log ticks')
    check(metrics['max_step_m']<.16 and abs(metrics['max_step_m']-float(fields['worst_step']))<1e-5,'frame jump or step/log mismatch')
    check(metrics['return_m']<.56 and metrics['min_y']>.1,'open circuit or below water')
    plan=load(P/'tests'/('hillside_'+job+'.json'))
    phases=fstep.findall(text)
    check(len(phases)==len(plan)==int(fields['legs']),'wrong number of legs')
    reverse=phases[0][0]!=plan[0][0]
    if reverse:plan=[[n,q[::-1]]for n,q in plan[::-1]]
    gate=job in ('kround','kyards','kvisit')
    exposures={m[1]:int(m[2]) for m in re.finditer(r'^EYE (\S+) .* ticks=(\d+)$',text,re.M)}
    if exposures:check(set(exposures)==set(load(P/'proof/hamlets/eyepoints.json'))|{'open_gate'} and 'PASS every exposure tied to a physical leg' in text,'missing walk photos')
    delay=int(phases[0][1]);gate_checks={}
    if gate:
        check('PASS K_GATE inside' in text and 'PASS K_GATE opened' in text,'missing gate E result')
        check(55<=delay<=120,'unexpected gate wait')
        check(norm(p[0]-[-288.65,26.40848,-163.65])<.16 and norm(p[:delay]-p[0]).max()<.025,'not waiting inside gate')
        crossed=np.flatnonzero((p[:-1,2]+166)*(p[1:,2]+166)<=0)
        usable=[i for i in crossed if abs(p[i,0]+288.65)<.5 and abs(p[i,1]-26.4)<.3]
        check(len(usable)>=2 and p[usable[0]+1,2]<p[usable[0],2] and p[usable[-1]+1,2]>p[usable[-1],2],'not walking through the physical gate both ways')
        gate_checks={'gate_wait_ticks':delay,'gate_out_tick':int(t[usable[0]]),'gate_in_tick':int(t[usable[-1]])}
    else:check(delay==0,'unexplained start delay')
    check(norm(p[0]-plan[0][1][0])<.395,'first frame not at origin')
    check(stride(p[delay:])['max_idle_ticks']<25,'unexpected stall outside the gate wait')
    doors=(args.data or P/'proof/hamlets/measure')/'doors.json'
    registry=load(doors) if doors.exists() and job in('kyards','kfronts')else {}
    visited={};legs=[];prev=delay;drive=0.;rawtargets=0;max_height_error=0.;max_height_label=''
    for (i,((name,first,end,movement,strpos,lost),(title,v)))in enumerate(zip(phases,plan)):
        a,b=int(first),int(end);q=np.asarray(v,float)
        check(a==prev and a<b<=len(p)and int(lost)==0 and name==title,'invalid phase '+name)
        sample=p[max(0,a-1):b];r0=sample[0];r1=sample[-1];logged=float(movement);drive+=logged
        check(norm(r0-q[0])<.66 and norm(xz(r1-q[-1]))<.52 and abs(r1[1]-q[-1,1])<.41,'endpoint mismatch '+name)
        check(norm(r1-np.fromstring(strpos,sep=','))<.0012,'reported vs recorded endpoint '+name)
        # Verify every waypoint in 3D in order, matching controller reach; avoid matching other floors.
        pos=0;high_error=0.;rawtargets+=len(q)
        for idx,tgt in enumerate(q):
            radius=.65 if idx==0 else .332
            while pos<len(sample):
                d=sample[pos]-tgt
                if d[0]*d[0]+d[2]*d[2]<=radius*radius and abs(d[1])<=.415:break
                pos+=1
            check(pos<len(sample),f'3D waypoint skipped {name} #{idx} {xyz(tgt)}')
            if abs(d[1])>high_error:high_error=abs(float(d[1]))
            if high_error>max_height_error:max_height_error=high_error;max_height_label=f'{name} #{idx}'
        diffs=norm(xz(np.diff(sample,axis=0)))
        held=0
        if name in exposures:
            check(exposures[name]==b,'wrong exposure tick')
            # With the off-screen renderer the camera settles for 3 simulation
            # frames and 3 draws spanning a further 2 physics frames. Check the player stood still in them.
            held=5
            check(norm(sample[-held:]-sample[-1]).max()<.001,'movement in camera hold')
        check(len(diffs)>=10+held and abs(float(diffs[:-(11+held)].sum())-logged)<(.025 if a==0 else .0035),'drive/11 brake tick mismatch '+name)
        if name.startswith('front '):
            k=name[len('front '):];check(k not in visited,'duplicated front '+k)
            foot=r0 if reverse else r1;target=q[0] if reverse else q[-1]
            if registry:check(k in registry and norm(target-registry[k][-1])<.006,'door registry mismatch '+k)
            gap=float(norm(xz(foot-target)));dy=abs(float(foot[1]-target[1]))
            check(gap<.35 and dy<.20,f'front out of tolerance {k} XZ={gap} dY={dy}')
            visited[k]=dict(at=xyz(foot),target=xyz(target),gap=round(gap,4),dy=round(dy,4),tick=int(t[a-1] if reverse else t[b-1]))
        legs.append(dict(phase=name,first_tick=int(t[a]),last_tick=int(t[b-1]),points=len(q),xyz_m=round(float(norm(np.diff(sample,axis=0)).sum()),4),drive_m=round(logged,4),target=xyz(q[-1]),arrived=xyz(r1)))
        prev=b
    check(prev==len(p) and abs(float(fields['movement_m'])-drive)<.0015,'missing final frames or drive total')
    if args.require46 and job in ('kyards','kfronts'):
        ids={f'Lo{i:02d}'for i in range(14)}|{f'Sc{i:02d}'for i in range(32)}
        check(set(visited)==ids and set(registry)==ids,'not 46 unique registered door landings')
    return dict(test=job,mode=mode,reverse=reverse,passed=int(passed),frames=len(p),airborne=0,body_hits=0,rays=int(fields['rays']),ordered_targets=rawtargets,
            drive_xz_m=round(drive,4),**metrics,**gate_checks,highest_ordered_visit_error_m=round(max_height_error,4),highest_error_near=max_height_label,
            doors_by_area=dict(c.Counter(group(k)for k in visited)),doors=visited,legs=legs)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stems',nargs='+');ap.add_argument('--root',type=Path,default=Path.cwd())
    ap.add_argument('--data',type=Path);ap.add_argument('--proof',type=Path);ap.add_argument('--out',type=Path,default=HERE/'verified.json')
    ap.add_argument('--require46',action='store_true',help='requires a complete yard test; checks the exact registry, not just a numerical count')
    args=ap.parse_args();result={};failures={}
    for s in args.stems:
        try:
            v=main(s,args);result[s]=v
            print('PASS',s,v['test'],v['mode'],'reverse='+str(v['reverse']),v['frames'],'grounded frames',v['xyz_m'],'xyz m; return',v['return_m'],'m; worst frame',v['max_step_m'],'m;',v['ordered_targets'],'visits;',v['doors_by_area'])
        except Exception as e:
            failures[s]=str(e);print('FAIL',s,str(e),file=sys.stderr)
    if args.require46 and not any(len(v['doors'])==46 for v in result.values()):failures['inventory']='no complete 46-door run'
    store(args.out.resolve(),dict(passed=result,failures=failures))
    sys.exit(1 if failures else 0)
