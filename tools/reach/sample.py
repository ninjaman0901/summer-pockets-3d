from pathlib import Path
import sys,json,math,re
q=Path(__file__).resolve().parents[2]/'proof/reach'
for filename in sys.argv[1:]:
 lines=(q/'logs'/(filename+'.log')).read_text().splitlines();t=0;ys=[]
 print(filename)
 for l in lines:
  m=re.match('J_STEP (.+) ticks=([0-9]+)-([0-9]+) movement_m=([^ ]+)',l)
  if not m:continue
  dist=float(m[4]);t+=dist;ys.append([m[1],dist,t])
  if m[1] in ('uphill among trees','headland earth','dirt track','camp',"captain's door",'leave camp to portal','between two tents','through brush to water'):print(m[1],round(dist,2),round(t,2))
 print('total',round(t,2))
 (q/'measure'/(filename+'_results.json')).write_text(json.dumps(ys,indent=1))
