"""Import in the integrator. No file changes or RNG changes: return a copy with seven XYZ root coordinates remapped."""
from pathlib import Path
from copy import deepcopy
import json
def patch(groves):
 out=deepcopy(groves)
 for q in json.loads(Path(__file__).with_name('seven.json').read_text()):
  x,y,z,h=q['old']
  matches=[i for i,row in enumerate(out['trees'])if row[0]==x and row[2]==z and row[3]==h]
  if not matches and q['new']in out['trees']:continue
  if len(matches)!=1:raise ValueError(('source changed',q['index'],q['old'],matches))
  out['trees'][matches[0]]=q['new']
 assert len(groves['trees'])==len(out['trees'])
 return out
if __name__=='__main__':
 source=json.loads(Path('assets/village/groves.json').read_text());edited=patch(source)
 print('verified',sum(a!=b for a,b in zip(source['trees'],edited['trees'])),'row changes in RAM, no project write')
