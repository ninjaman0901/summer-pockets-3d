"""Summarise an exported forest/campus scene, reporting foot and eye issues separately.
Usage from the project directory: python scan_report.py FRAME.mesh [--jobs headland inland schoolrows]
  - Use --accept 'new-*' --mode both --jobs headland inland school hillback for the final 9-job suite.
  - The --scanner file must be compiled from tools/forest_scan.cc. Nothing is written by this script.
  - The normal exit condition is actual eye level. --strict includes foot, knee and shoulder contacts.
"""
import argparse,re,sys,subprocess
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('mesh',type=Path)
ap.add_argument('--jobs',nargs='+',default=['headland','inland','schoolrows'])
ap.add_argument('--scanner',type=Path,default=D/'scan')
ap.add_argument('--source',choices=['recorded','shoulders','combined'],default='combined')
ap.add_argument('--mode',choices=['latest','walk','run','both'],default='latest')
ap.add_argument('--accept',default='*')
ap.add_argument('--logdir',type=Path,default=Path('proof/hillside/logs'))
ap.add_argument('--offsets')
ap.add_argument('--strict',action='store_true')
ap.add_argument('--detail',action='store_true')
a=ap.parse_args();fail=False
print('selection\tprobe_count\tcontacts_at_any_standard_height\tstandard_1.579m\teye_1.65m\ttrigger_pairs_1.65m')
for job in a.jobs:
 result={}
 for which in ('combined','eye'):
  cmd=[sys.executable,'-B',str(D/'glade_check.py'),str(a.mesh),'--jobs',job,'--which',which,'--mode',a.mode,'--accept',a.accept,'--source',a.source,'--logdir',str(a.logdir),'--scanner',str(a.scanner)]
  if a.offsets:cmd.append('--offsets='+a.offsets)
  r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  if which=='combined' or r.returncode not in (0,1):print(r.stderr,end='',file=sys.stderr)
  tail=next((q for q in r.stdout.splitlines()if q.startswith('TRIANGLE_AUDIT ')),None)
  if tail is None or r.returncode not in (0,1):
   if which!='combined':print(r.stderr,end='',file=sys.stderr)
   raise SystemExit('INVALID OR INCOMPLETE SCAN: '+job+' '+which)
  result[which]={k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',tail)}
  if which=='eye':crosses=[q.split('\t')for q in r.stdout.splitlines()if q.startswith('CROSS\t')and q.split('\t')[5]=='3']
 b=result['combined'];e=result['eye']
 if b['tracks']!=e['tracks']or b['triangles']!=e['triangles']:raise SystemExit('Input changed while scanning '+job)
 print(job,b['tracks'],b['body_hits'],b['eye_hits'],e['eye_hits'],len(crosses),sep='\t')
 if a.detail:
  for q in crosses:print('EYE',job,q[1],q[2],q[3],'offset',q[4],'probe_XZ',q[6],q[8],'plant_XZ',q[12],q[14],sep='\t')
 fail|=bool(e['eye_hits'] or b['eye_hits'] or (a.strict and b['body_hits']))
sys.exit(int(fail))
