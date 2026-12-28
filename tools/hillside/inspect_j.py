#!/usr/bin/env python3
"""Reconcile Godot 4 physical-frame J traces and the old suite, independently.
Run from project root: python -B /tmp/j_validation_draft/inspect_j.py [--pilot].
No project import or write. JSON defaults to /tmp/j_validation_draft.
No first-tick extrapolation: XYZ/XZ are the sums of consecutive recorded samples.
The drive-only logger excludes the last 11 brake ticks per leg. Reconstruct them
separately. No evidence of a scene reset != proof of no invisible controller reset.
"""
import argparse,csv,hashlib,json,os,re,sys
from pathlib import Path
import numpy as np
A=argparse.ArgumentParser(description=__doc__)
A.add_argument('--root',type=Path,default=Path.cwd())
A.add_argument('--proof',type=Path,help='alternative proof/hillside or J_ROOT')
A.add_argument('--pilot',action='store_true',help='allow partial preliminary logs, not release certification')
A.add_argument('--nohash',action='store_true',help='skip expensive source and destination hash comparisons')
A.add_argument('--output',type=Path,default=None)
A.add_argument('--more',nargs='*',default=[],help='extra log stems (without .log) to reconcile')
A.add_argument('--skip-base',action='store_true',help='skip required standard J and old suite; for --more only')
opt=A.parse_args()
P=opt.root.resolve(); Q=(opt.proof or P/'proof/hillside').resolve(); L=Q/'logs'; V=P/'assets/village'
B=Path(os.environ.get('HILL_SOURCE',str(P.parent/'Summer-Pockets-3D-P1-BreathingIsland-Preview'))).resolve()
baseline=B/'assets/village'
OUT=opt.output or Path('/tmp/j_validation_draft')/('pilot.json' if opt.pilot else 'verified.json')
def load(f):return json.loads(Path(f).read_text())
def a(k):return load(V/(k+'.json'))
def b(k):return load(baseline/(k+'.json'))
def fmt(n):return round(float(n),6)
def put(q):return np.asarray(q,float).round(5).tolist()
def lens(q):return np.linalg.norm(q,axis=-1)
def xz(q):return np.asarray(q,float)[:,[0,-1]]
def jread(k):
    f=P/'tests'/('hillside_'+k+'.json')
    return load(f)
def check(x,msg):
    if not x:raise ValueError(msg)
def digest(f,kind='sha256'):
    h=hashlib.new(kind)
    with open(f,'rb') as fp:
        for piece in iter(lambda:fp.read(1048576),b''):h.update(piece)
    return h.hexdigest()
def bounddist(allpts,segments,limit=36.0,sign=False):
    """Exact horizontal distance to the nearest *segment*, clipped only for the bounding-box cull."""
    p=xz(allpts); px,pz=p.T; x1,z1=p.min(0)-limit; x2,z2=p.max(0)+limit
    d=np.full(len(p),np.inf); signed=np.zeros(len(p))
    for rows in segments:
        seq=xz(rows)
        lo=np.minimum(seq[:-1],seq[1:]);hi=np.maximum(seq[:-1],seq[1:])
        idx=np.flatnonzero((lo[:,0]<=x2)&(hi[:,0]>=x1)&(lo[:,1]<=z2)&(hi[:,1]>=z1))
        for i in idx:
            u,v=seq[i+1]-seq[i];ll=u*u+v*v
            if ll<1.e-10:continue
            dx=px-seq[i,0];dz=pz-seq[i,1]
            t=np.clip((dx*u+dz*v)/ll,0.,1.)
            ds=(dx-t*u)**2+(dz-t*v)**2
            if sign:
                better=ds<d;signed[better]=np.sign(u*dz[better]-v*dx[better])
            d=np.minimum(d,ds)
    if np.max(d)>=limit**2:
        if limit>2000:raise ValueError('missing or unbounded road network')
        return bounddist(allpts,segments,limit*2,sign)
    return np.sqrt(d)*signed if sign else np.sqrt(d)
def offsets(p,d):
    dd=(d[1:]+d[:-1])*.5
    lengths=lens(np.diff(xz(p),axis=0))
    return dict(max_m=fmt(d.max()),max_at=put(p[d.argmax()]),over_m={str(i):fmt(lengths[dd>i].sum()) for i in (2,3,4,6,10,15,20)})
def low_high_diag(q):
    q=np.asarray(q); return [fmt(q.min()),fmt(q.max())]
def raw_stats(q):
    diff=np.diff(q,axis=0);ss=lens(diff);hh=lens(xz(diff));dy=diff[:,1]
    return {'xz_m':fmt(hh.sum()),'xyz_m':fmt(ss.sum()),'max_step_m':fmt(ss.max()),'max_dy_m':fmt(abs(dy).max()),'min_max_y_m':low_high_diag(q[:,1]),'max_still_ticks':int(np.diff(np.r_[-1,np.flatnonzero(hh>1.e-6),len(ss)]).max()-1),'end_to_start_m':fmt(lens(q[-1]-q[0]))}
def read_trace(f):
    with f.open(newline='') as fp:
        reader=csv.reader(fp)
        header=next(reader);check(header[:5]==['tick','x','y','z','grounded'],'CSV header')
        rows=list(reader)
        check(len(rows)>1 and all(len(row)==len(header) for row in rows),'incomplete or damaged CSV')
        check(all(r[4]=='true' for r in rows),'CSV contains non-grounded sample')
        ticks=np.array([int(r[0]) for r in rows],dtype='i8'); pts=np.array([r[1:4] for r in rows],float)
        check(np.all(np.diff(ticks)==1),'noncontiguous or repeated ticks')
        check(np.isfinite(pts).all(),'nonfinite position')
        for n,field in enumerate(header):
            if field in ('flying','reset','reposition','wet','teleported','flight'):
                check(all(r[n] in ('false','0') for r in rows),field+' flagged')
            if field in ('scene','player_id','scene_id','world_id'):
                check(len({r[n] for r in rows})==1,'scene/player object changed')
    return ticks,pts
def refs():
    # Same projected world conventions in I & J. K41+ is underground, not a surface road.
    t=b('terrain_contract');w=b('woodlane');k=b('kamome_route_waypoints');coast=b('coast_walk');ring=np.array(t['ring_centerline_xyz'])
    ring[w['s']:w['d']+1]=w['lane'][::-1]
    visible=[ring,*t['trails'].values(),t['lighthouse_spur_xyz'],t['port_connector_xyz'],b('mountain_route')['centerline'],k['walk_waypoints'][:42],k['siding'],k['store_siding'],k['forest_curve'],[w['forest'][162],k['walk_waypoints'][0]]]
    visible.extend(r['points'] for r in coast['loop']+coast['spurs'])
    visible.extend(b('household_lanes'));visible.extend(r['approach'] for r in b('paddy_entry'))
    visible.extend(r['approach'] for r in b('hamlets') if len(r.get('approach',[]))>1)
    visible.extend([b('school_grade')['route'], *[r['points'] for r in b('school_alleys')]])
    # More conservative: count previous QA traverses through existing unmarked meadows as well.
    extras=[*k['glades'].values(),*[row['xyz'] for row in b('cape_woods')['qa_walks'].values()]]
    return visible,extras
visible,extras=refs()
h=a('hillside_paths')
hubs={'forest_junction':np.array(h['branch'][0]),'K06_rail_meet':np.array(h['branch'][-1]),'school_top':np.array(h['middle'][0]),'bank_cross':np.array(h['middle'][-1]),'east_opening':np.array(h['east'][21])}
fstep=re.compile(r'^J_STEP (.+?) ticks=(\d+)-(\d+) movement_m=([\d.eE+-]+) position=\(([^)]+)\) lost=(\d+)',re.M)
summary=re.compile(r'^J_HILL_([A-Z0-9_]+)_(WALK|RUN) (\d+)/(\d+) (.+)$',re.M)
numeric=re.compile(r'(\w+)=([\d.eE+-]+)(?:\s|$)')
bad=re.compile(r'^(?:FAIL\b|ERROR\b|SCRIPT ERROR|WARNING\b|BREAK\b|ROUTE BLOCKED\b|CONTACT\b|FATAL\b)',re.M)
def validate_meta(t):
    check(not bad.search(t),'error, block, assertion or warning in log')
    for mark in ('Godot Engine v4.4.1.', 'HARBOR_TERRACE active','PORT4_ROADSIDE_READY'):
        check(t.count(mark)==1,'not one boot: '+mark)
def validate_j(stem):
    log=L/(stem+'.log');f=L/(stem+'.csv');text=log.read_text()
    validate_meta(text)
    footers=summary.findall(text)
    check(len(footers)==1,'missing or duplicate final status')
    job,mode,passes,checks,attributes=footers[0];job=job.lower();fields=dict(numeric.findall(attributes));run=mode=='RUN'
    check(passes==checks and int(passes)>=3,'failed checks')
    check('PASS controller grounded across drive, turns and braking' in text and 'PASS grounded arrival' in text,'ground/flight assertion absent')
    check('PASS return to first point on foot' in text,'no completed return')
    check(int(fields['airborne'])==0 and int(fields.get('exposed','0'))==0,'air or flight flagged')
    ticks,q=read_trace(f); st=raw_stats(q)
    check(len(q)==int(fields['ticks']),'tick count/log mismatch')
    check(st['max_step_m']<.16 and abs(st['max_step_m']-float(fields['worst_step']))<.00001,'frame jump or step/log mismatch')
    check(st['end_to_start_m']<.56 and st['min_max_y_m'][0]>.1,'return or water error')
    check(st['max_still_ticks']<20,'stopped more than 19 frames')
    phases=fstep.findall(text); planned=jread(job)
    check(len(phases)==int(fields['legs'])==len(planned),'unexpected leg count')
    if phases[0][0]!=planned[0][0]:
        planned=[[name,p[::-1]]for name,p in planned[::-1]]
    check(len(planned)>1 and np.linalg.norm(np.subtract(planned[0][1][0],planned[-1][1][-1]))<.20,'plan not a return circuit')
    # J starts are official player spawns (the first trace row is already one step after W).
    anchors={'reveal':'capewood','link':'midfork','cape':'firgrove','soil':'inlandfan','east':'eastfern','ridge':'fieldmargin','shoulders':'midfork','cove':'slopepath','uphill':'slopepath','hillback':'bankfoot','school':'middlelane','poollink':'pooldescent','piercove':'arrival','ringcove':'arrival','pierschool':'arrival'}
    origin=anchors.get(job)
    if origin in starts:
        check(lens(q[0]-starts[origin])<.27,'first frame not near designated start')
    legs=[];last=0;total_m=0.;total_nominal=0.;total_xyz=0.;total_xz=0.;all_over=0
    for i,((name,first,end,drive,endpoint,lost),(label,path)) in enumerate(zip(phases,planned)):
        first=int(first);end=int(end);expected=np.array(path,float);logged=float(drive)
        check(first==last and first<end<=len(q),'missing or overlapping phase '+name)
        check(lost=='0' and label==name,'lost ticks or wrong phase '+name)
        z=q[max(0,first-1):end]
        check(lens(z[-1]-np.fromstring(endpoint,sep=','))<.001,'CSV vs log endpoint '+name)
        check(lens(z[0]-expected[0])<.655,'skipped start '+name)
        check(lens((z[-1]-expected[-1])[::2])<.52 and abs(z[-1,1]-expected[-1,1])<.41,'missed target '+name)
        # Require every target to have been visited in order, not just the endpoints.
        pos=0;visits=[]
        for idx,(cx,cy,cz) in enumerate(expected):
            dx=z[pos:,0]-cx;dz=z[pos:,2]-cz
            radius=.33 if idx else .655
            nearby=np.flatnonzero(dx*dx+dz*dz<=radius**2)
            check(len(nearby)>0,'missed ordered waypoint '+name+' #'+str(idx))
            pos+=int(nearby[0]);visits.append(pos)
        nominal=float(lens(np.diff(xz(expected),axis=0)).sum());total_nominal+=nominal
        diff=np.diff(z,axis=0); ds=lens(xz(diff));xyz=lens(diff).sum()
        # End of _go releases W+Shift and waits 11 simulation ticks; logs omit those ticks.
        brake=ds[-11:].sum();moving=ds[:-11].sum();err=logged-moving
        check(abs(err)<(.025 if first==0 else .002),'drive/braking reconciliation failed '+name+' residual='+str(err))
        total_m+=logged;total_xyz+=xyz;total_xz+=ds.sum();last=end
        rec={'leg':name,'tick0':int(ticks[first]),'tick1':int(ticks[end-1]),'ticks':end-first,'ordered_targets':len(expected),'drive_xz_m':fmt(logged),'trace_xz_m':fmt(ds.sum()),'trace_xyz_m':fmt(xyz),'brake_xz_m':fmt(brake),'drive_minus_sampled_drive_m':fmt(err),'target':put(expected[-1]),'at':put(z[-1]),'end_y_error_m':fmt(z[-1,1]-expected[-1,1]),'net_dy_m':fmt(z[-1,1]-z[0,1])}
        for k,hub in hubs.items():
            e=lens(xz(z)-hub[::2])
            j=int(e.argmin())
            if e[j]<.35:
                rr={'tick':int(ticks[max(0,first-1)+j]),'xz_gap_m':fmt(e[j]),'y_m':fmt(z[j,1]),'target_y_m':fmt(hub[1]),'dy_m':fmt(z[j,1]-hub[1])}
                rec.setdefault('hubs',{})[k]=rr
                check(abs(rr['dy_m'])<.35,'wrong height at '+k)
        if name in ('east lane','east lane back'):
            check('east_opening' in rec.get('hubs',{}),'east lane missed opened wall')
        forest=job in ('cape','east','ridge','soil','link','shoulders') or name.startswith('mid-slope opening')
        if forest:
            d=bounddist(z,visible);extra=bounddist(z,extras,limit=85.)
            rec['from_legacy_axes_xz']=offsets(z,d)
            rec['including_prior_QA_traverses_xz']=offsets(z,np.minimum(d,extra))
        if 'shoulder' in name:
            side=bounddist(z,[h['branch']],sign=True)
            rec['signed_to_branch_xz_m']=low_high_diag(side)
            rec['from_branch_xz']=offsets(z,abs(side))
            if 'north shoulder' in name: check(side.max()>3,'north shoulder is not off path')
            if 'south shoulder' in name: check(side.min()<-3,'south shoulder is not off path')
        if job in ('soil','ridge','cape','east'):
            check(rec['including_prior_QA_traverses_xz']['max_m']>5,'no excursion away from old corridors')
        legs.append(rec)
    check(last==len(q),'unassigned samples')
    check(abs(total_m-float(fields['movement_m']))<.00003 and total_m>total_nominal*.965,'drive or nominal length mismatch')
    check(abs(total_xyz-st['xyz_m'])<.00001 and abs(total_xz-st['xz_m'])<.00001,'integration boundary error')
    check(max(lens(xz(np.diff(q,axis=0))))<(.119 if run else .074),'wrong nominal speed')
    check(np.percentile(lens(xz(np.diff(q,axis=0))),75)>(.068 if run else .037),'speed evidence weaker than run/walk label')
    return {'job':job,'mode':mode,'start':origin,'source':stem,'passing_checks':int(passes),'legs':len(legs),'ticks':len(q),'tick0':int(ticks[0]),'tick1':int(ticks[-1]),'grounded':len(q),'missing_ticks':0,'observed_boot_sequences':1,'first':put(q[0]),'last':put(q[-1]),'drive_xz_m':fmt(total_m),'nominal_xz_m':fmt(total_nominal),'harbor_overhead_rays':int(fields.get('rays','0')),'log_sha256':digest(log),'trace_sha256':digest(f),**st,'parts':legs}
def gd_starts():
    text=(P/'scripts/main_island.gd').read_text()
    all_starts={m:np.fromstring(v,sep=',') for m,v in re.findall(r'"([\w]+)"\s*:\s*\[\s*Vector3\(([^)]+)\)',text)}
    all_starts['arrival']=np.fromstring(re.search(r'const SPAWN := Vector3\(([^)]+)\)',text).group(1),sep=',')
    return all_starts
starts=gd_starts()
def launch_audit():
    issues=[];warn=[];assets=[];aex=[]
    launcher=(P/'run-summer-pockets.sh').read_text()
    main=(P/'scripts/main_island.gd').read_text()
    atlas=(P/'scripts/island_atlas.gd').read_text()
    for k in ['HillsideJoinery.glb','hillside_paths.json','FishingTrack.glb','woodlane.dat','headland_wear.dat','home_approaches.dat','rail_glade.dat']:
        if k.split('.')[0] not in launcher:warn.append('launcher does not list '+k)
    if 'hillside_paths.json' not in atlas and 'middle_lane' not in atlas:warn.append('atlas does not reference the J center lane')
    if not re.search(r'\.side\b|\[.side.\]|\.paths\[0\]|side_to_middle|pool_link',atlas):warn.append('check map link from existing pool front to center lane')
    for item in re.findall(r'res://(assets/[^"]+?\.glb)',main):
        if not (P/item).is_file():issues.append('missing landmark '+item)
    imported=[p for d in ('terrain','landmarks','village') for p in (P/'assets'/d).glob('*.glb')]
    imported+=list((P/'lighting').glob('*.png'))+list((P/'assets/village').glob('*.png'))
    for src in sorted(imported):
        try:
            remap=Path(str(src)+'.import').read_text()
            out=P/re.search(r'^path(?:\.\w+)?="res://(.+)"',remap,re.M).group(1)
            check(out.stat().st_size>0,'empty import')
            info=Path(re.sub(r'(?:\.s3tc|\.etc2|\.bptc)?\.(?:scn|ctex)$','.md5',str(out))).read_text()
            if not opt.nohash:
                for key,path in [('source',src),('dest',out)]:
                    check(key+'_md5="'+digest(path,'md5')+'"' in info,'import '+key+' hash mismatch')
            assets.append(src.name)
        except Exception as exc:issues.append(src.name+' '+str(exc))
    for rel,n in [('woodlane.dat',1501*501*4),('headland_wear.dat',821*861*2),('rail_glade.dat',601*301*4),('home_approaches.dat',489984)]:
        if (P/'lighting'/rel).stat().st_size!=n:issues.append('texture size mismatch '+rel)
    if B.is_dir():
        for rel in ['scripts/player_controller.gd','scenes/player/player.tscn','scripts/school_gate.gd','scripts/school_ascent.gd','scripts/mountain_access.gd','scripts/inland_water_guard.gd']:
            if digest(P/rel)!=digest(B/rel):warn.append('changed control or guard: '+rel)
    for file,funcs in [('verify_hillside',['_run']),('verify_massif_links',['_begin','_frame','_finish']),('verify_p1_walkabout',['_leg']),('verify_kato_walk',['_record_tick']),('verify_round_island_walk',['_go','_drive_point'])]:
        gd=(P/'tests'/(file+'.gd')).read_text()
        for func in funcs:
            m=re.search(r'^func '+func+r'\(.*?(?=^func |\Z)',gd,re.M|re.S)
            if not m or re.search(r'player\.(?:global_position|position|velocity|transform|global_transform|is_flying)\s*[-+]?=(?!=)|\.request_flight_toggle\(|\bKEY_F\b|reload_current_scene|change_scene_to',m.group()):
                issues.append('review movement writes: '+file+'::'+func)
    landing=Q/'optional-starts.json'
    if landing.is_file():
        rows=load(landing)
        if len(rows)!=len(starts) or set(r['id'] for r in rows)!=set(starts):issues.append('start list count or ID changed')
        for r in rows:
            if not (r['ok'] and r['floor'] and not r['wet'] and r['dx']<.20 and abs(r['dy'])<.38):issues.append('unstable start '+r['id'])
            if r['id'] not in starts or lens(np.subtract(starts[r['id']],r['pos']))>.001:issues.append('stale starting point '+r['id'])
        aex=[{'id':r['id'],'dx':fmt(r['dx']),'dy':fmt(r['dy']),'floor_normal_y':fmt(r['normal'])} for r in rows if r['id'] in ('slopepath','midfork','firgrove','eastfern','inlandfan','fieldmargin','middlelane','bankfoot','eastrow','twolots')]
        if len(aex)!=10:issues.append('new starts not all present')
    else:warn.append('optional landings not available yet')
    return dict(verified_imports=len(assets),full_hash_check=not opt.nohash,listed_starts=len(starts),new_landings=aex,errors=issues,warnings=warn)
def summarize_old():
    status=[];errors=[]
    lines=(L/'old-tests.report').read_text().splitlines()
    for ln in lines:
        m=re.match(r'^(\S+) status=(\d+) (\S+) (\d+)/(\d+)\b',ln)
        if not m:
            errors.append('unrecognized report: '+ln[:80]);continue
        key,code,test,ok,total=m.groups()
        txt=(L/(key+'.log')).read_text()
        if code!='0' or ok!=total or not txt.rstrip().endswith(ln.split(' ',2)[2]) or bad.search(txt):
            errors.append('old log or exit status failed: '+key)
        r={'name':key,'test':test,'passes':int(ok),'checks':int(total)}
        csvpath=L/(key+'.csv')
        if csvpath.is_file() and csvpath.stat().st_size>100 and 'ticks=' in ln:
            try:
                ticks,q=read_trace(csvpath);fields=dict(numeric.findall(ln));st=raw_stats(q)
                check(len(q)==int(fields['ticks']),'wrong sample count')
                check(st['max_step_m']<.16 and abs(st['max_step_m']-float(fields['worst_step']))<.00001,'wrong stride')
                r['sampled']={'ticks':len(q),**st}
            except Exception as ex: errors.append('old trace '+key+' '+str(ex))
        status.append(r)
    if len(status)<22 or len(set(r['name'] for r in status))!=len(status):errors.append('incomplete or duplicate old regression')
    return {'groups':len(status),'passes':sum(r['passes'] for r in status),'checks':sum(r['checks'] for r in status),'ticks_verified':sum(r.get('sampled',{}).get('ticks',0) for r in status),'errors':errors,'details':status}
def batch():
    core=['school','hillback','cape','east','soil','ridge','shoulders','link','cove']
    if opt.skip_base:return opt.more
    if opt.pilot:
        pilots=['street-walk','street-run','lowtrial','trial-link','trial-shoulders','rerun-cape','rerun-east','trial-soil','trial-ridge','trial-cove','rerun-cove']
        return pilots+opt.more
    return ['new-'+job+suffix for job in core for suffix in ('','--sprint')]+opt.more
result={'pilot':opt.pilot,'scope':'Independent trace audit only; no engine calls. XYZ and XZ sum observed consecutive feet samples including braking, no first-tick extrapolation. Road offsets are horizontal distances to the previous revision’s surface axes (not lane edges); combined offsets also include historic QA-only meadow traverses. No decorative or visual clearance claim.','release_errors':[],'routes':[]}
release=result['release_errors']
if not opt.skip_base:
    for key,probe in [('startup',launch_audit),('legacy',summarize_old)]:
        try:
            result[key]=probe();release.extend(result[key]['errors'])
            print(key, {k:v for k,v in result[key].items() if k not in ['details','new_landings']})
        except Exception as e:
            release.append(key+': '+str(e))
for stem in batch():
    try:
        rec=validate_j(stem)
        if stem.startswith('new-') and not opt.pilot and stem not in opt.more:
            check(stem=='new-'+rec['job']+('--sprint' if rec['mode']=='RUN' else ''),'filename mode mismatch')
        result['routes'].append(rec)
        print(stem,'n',rec['ticks'],'drive',rec['drive_xz_m'],'XZ',rec['xz_m'],'XYZ',rec['xyz_m'],'max step',rec['max_step_m'],'gap',rec['end_to_start_m'])
        for s in rec['parts']:
            if 'from_legacy_axes_xz' in s: print(' ',s['leg'],'old/QA max',s['from_legacy_axes_xz']['max_m'],s['including_prior_QA_traverses_xz']['max_m'],'over10 m',s['including_prior_QA_traverses_xz']['over_m']['10'],'branch',s.get('signed_to_branch_xz_m','-'))
    except Exception as err:
        release.append(stem+': '+str(err));print('FAIL',stem,str(err))
result['totals']={'paired_runs':len(result['routes']),'sampled_ticks':sum(s['ticks'] for s in result['routes']),'grounded':sum(s['grounded'] for s in result['routes']),'ordered_targets':sum(r['ordered_targets'] for s in result['routes'] for r in s['parts']),'checks_passed':sum(s['passing_checks'] for s in result['routes']),'max_step_m':max([s['max_step_m'] for s in result['routes']] or [None])}
print('totals',result['totals'],'errors',release)
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
sys.exit(1 if release else 0)
