"""Offline check of actual KATO_TRACE or parallel survey lines against a live FOREST_SCAN export.
Run at project root with tools and tools/hillside on PYTHONPATH. Does not start Godot or write files.
python glade_check.py FRAME.mesh --jobs inland schoolrows --which combined | SCANNER /dev/stdin
python glade_check.py FRAME.mesh --jobs all --which eye --source recorded --accept 'new-*' --scanner SCANNER
SCANNER is built from tools/forest_scan.cc. --which eye shifts the standard eye probe from 1.579
to exactly 1.65 m; in this mode only eye_hits is meaningful, lower probe heights also move by .071.
The five offset probes are optical diagnostics ONLY. Do not count them as actual movement frames.
"""
from pathlib import Path
import argparse,fnmatch,json,os,re,struct,subprocess,sys
import numpy as np
import numeric as m
A=Path('assets/village')
GROUPS={'headland':['cape','east'],'inland':['soil','ridge','shoulders','link','cove'],
        'schoolrows':['school','hillback','poollink'],'long':['piercove','pierschool','ringcove']}
GROUPS['regional']=GROUPS['headland']+GROUPS['inland']+GROUPS['schoolrows']
GROUPS['all']=sorted(p.stem[9:] for p in Path('tests').glob('hillside_*.json'))
def note(*s):print(*s,file=sys.stderr)
def expand(rows):
 jobs=[]
 for arg in rows:
  for k in arg.split(','):
   for item in GROUPS.get(k,[k]):
    if item not in GROUPS['all']:raise ValueError('Unknown job '+item+'; expected '+str(GROUPS))
    if item not in jobs:jobs.append(item)
 return jobs
def csvroute(p):
 a=np.loadtxt(p,delimiter=',',skiprows=1,usecols=(1,2,3),ndmin=2)
 if not len(a) or not np.all(np.isfinite(a)):raise ValueError('Empty or invalid trace: '+str(p))
 return np.c_[a,np.zeros(len(a))]
def traces(args,jobs):
 manual=list(args.csv)
 if args.cape_csv:manual.append(args.cape_csv)
 if args.east_csv:manual.append(args.east_csv)
 for file in manual:yield 'trace/'+file.stem,csvroute(file)
 if args.csv and not args.jobs:return
 pool={}
 for file in args.logdir.glob('*.csv'):
  log=file.with_suffix('.log')
  if not log.exists() or not fnmatch.fnmatch(file.stem,args.accept):continue
  matches=re.findall(r'^J_HILL_(\w+)_(RUN|WALK) (\d+)/(\d+) ',log.read_text(errors='replace'),re.M)
  if not matches:continue
  tag,mode,n,mx=matches[-1];tag=tag.lower()
  if n!=mx or tag not in jobs:continue
  if args.mode in ('walk','run') and args.mode.upper()!=mode:continue
  pool.setdefault(tag,[]).append((file.stat().st_mtime_ns,mode,file))
 for tag in jobs:
  if tag=='cape' and args.cape_csv or tag=='east' and args.east_csv:continue
  options=sorted(pool.get(tag,[]),reverse=True)
  if args.mode=='both':
   selected=[next((p for p in options if p[1]==kind),None)for kind in ('RUN','WALK')]
   if None in selected and not args.partial:raise ValueError('No passing WALK+RUN pair: '+tag)
   options=[p for p in selected if p]
  else:options=options[:1]
  if not options:
   if not args.partial:raise ValueError('No passing trace for '+tag+' under '+str(args.logdir)+' matching '+args.accept+'; use --partial or explicit --csv if appropriate.')
   note('MISSING TRACE:',tag);continue
  for _,mode,file in options:yield tag+'/'+mode+'/'+file.stem,csvroute(file)
class Floors:
 def __init__(self):
  self.field=None
  if os.environ.get('SEAWALL_FIELD_MODULE'):
   from seawall_surface import Field
   self.field=Field(A,'ground CampusEntryGround MountainTrail')
   g=m.GLB(A/'KamomeCove.glb');k='KamomeSolids-colonly';self.field.add('cove',g.read(k)[g.read(k,'indices')])
  self.fallback=0
 def __call__(self,x,z,ref,strict):
  if strict:return m.h(m.ori,x,z)
  # Do not snap a tunnel point to the hill above or interpolate spurious cliff steps.
  h=self.field(np.c_[x,z]) if self.field is not None else m.h(m.ori,x,z)
  good=np.isfinite(h)&(abs(h-ref)<.64)
  self.fallback+=int(np.sum(~good))
  return np.where(good,h,ref)
def offsets(line,dist,spacing,floor,strict):
 q=line[:,[0,2]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 t=np.linspace(0,s[-1],max(2,int(s[-1]/spacing)+1));x,y,z=[np.interp(t,s,q0)for q0 in line.T]
 a,b=np.gradient(x),np.gradient(z);L=np.maximum(1.e-4,np.hypot(a,b))
 out=[]
 for w in dist:
  u=x-w*b/L;v=z+w*a/L
  out.append(np.c_[u,floor(u,v,y,strict),v,t*0+w])
 return np.vstack(out)
def lateral(args,jobs):
 floor=Floors();seen=set()
 for tag in jobs:
  doc=json.loads((Path('tests')/('hillside_'+tag+'.json')).read_text())
  for label,points in doc:
   q=np.asarray(points,float)
   if len(q)<2:continue
   sig=min(q.round(4).tobytes(),q[::-1].round(4).tobytes())
   if sig in seen:continue
   seen.add(sig)
   if args.legs and not re.search(args.legs,label,re.I):continue
   dist=args.offsets
   if dist is None:
    w=.85 if tag in GROUPS['headland'] else .60 if tag in GROUPS['schoolrows'] or tag=='pierschool' else .55
    dist=[-w,-.4 if w==.85 else -.5*w,0,.4 if w==.85 else .5*w,w]
   yield tag+'/sides/'+label,offsets(q,dist,args.step,floor,tag in GROUPS['headland'])
 if floor.fallback:note('SURVEY only: route-height fallback at',floor.fallback,'points (vertical layers, cliffs or missing field). Recorded traces untouched.')
def trails(args):
 jobs=expand(args.jobs or ([] if args.csv else ['headland']))
 if args.which=='legacy':
  floor=Floors()
  for name,route in m.wood['qa_walks'].items():yield name,offsets(np.asarray(route['xyz']),[-.63,0,.63],args.step,floor,True)
  return
 src=args.source if args.which in ('eye','combined') else args.which
 if src in ('recorded','combined'):yield from traces(args,jobs)
 if src in ('shoulders','combined'):yield from lateral(args,jobs)
def emit(args,wr):
 n=0
 for name,route in trails(args):
  if not np.all(np.isfinite(route)):raise ValueError('Nonfinite data in '+name)
  note('SCANNING',name,len(route))
  n+=len(route)
  buf=name.encode()
  if args.which=='eye':route[:,1]+=.071
  wr(struct.pack('<I',len(buf)));wr(buf);wr(struct.pack('<I',len(route)));wr(route.astype('<f4').tobytes())
 if n==0:raise ValueError('No traces selected')
 note('INPUT probes',n,'eye height',1.65 if args.which=='eye' else 1.579,'from',args.live_mesh.name)
 wr(struct.pack('<I',0))
 with args.live_mesh.open('rb') as mesh:
  def number():return struct.unpack('<I',mesh.read(4))[0]
  while (n:=number()):
   if n>4096:raise ValueError('Invalid scene export')
   mesh.seek(n,1);mesh.seek(number()*16,1)
  while (chunk:=mesh.read(1<<20)):wr(chunk)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('live_mesh',type=Path)
 ap.add_argument('--which',choices=['recorded','shoulders','combined','legacy','eye'],default='combined')
 ap.add_argument('--source',choices=['recorded','shoulders','combined'],default='combined',help='probe selection for eye and combined')
 ap.add_argument('--jobs','--job',nargs='+',help='headland (default), inland, schoolrows, regional, long, all or any hillside_<job>.json job')
 ap.add_argument('--mode',choices=['latest','both','walk','run'],default='latest',help='newest passing movement log per selected job')
 ap.add_argument('--accept',default='*',help='CSV filename stem glob, e.g. new-*')
 ap.add_argument('--logdir',type=Path,default=Path('proof/hillside/logs'))
 ap.add_argument('--partial',action='store_true',help='warn and continue if a selected successful trace is missing')
 ap.add_argument('--legs',help='regex on survey leg names; only filters the extra shoulder probes')
 ap.add_argument('--step',type=float,default=.136)
 ap.add_argument('--offsets',type=lambda s:[float(t)for t in s.split(',')],help='e.g. --offsets=-.55,-.25,0,.25,.55')
 ap.add_argument('--csv',action='append',default=[],type=Path,help='use any KATO_TRACE file, repeatable; without --jobs no auto-traces added')
 for k in ('cape','east'):ap.add_argument('--'+k+'-csv',type=Path)
 ap.add_argument('--scanner',type=Path,help='optional prebuilt tools/forest_scan.cc binary; otherwise write survey stream to stdout')
 a=ap.parse_args()
 if a.scanner:
  with subprocess.Popen([str(a.scanner.resolve()),'/dev/stdin'],stdin=subprocess.PIPE)as proc:
   emit(a,proc.stdin.write);proc.stdin.close();sys.exit(proc.wait())
 else:emit(a,sys.stdout.buffer.write)
