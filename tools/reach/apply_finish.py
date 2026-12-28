"""Finish a *fresh generated delta only*, never a full project or older preview."""
from pathlib import Path
import sys,hashlib,json,shutil
here=Path(__file__).resolve().parent
q=Path(sys.argv[1]).resolve()
assert not (q/'project.godot').exists() and (q/'measure').is_dir(), 'Pass only the new delta from SourceN/rebuild.py'
mods=['scripts/main_island.gd','scripts/island_atlas.gd','scripts/pond_setup.gd','lighting/pond_mirror.gdshader','lighting/south_reach.gdshaderinc']
trees='assets/village/reach_woods.json'
raw=json.loads((here/'SourceN/n-output.json').read_text())
for k in mods+[trees]:
 if hashlib.sha256((q/k).read_bytes()).hexdigest()!=raw[k]:raise ValueError('Not a fresh N delta: '+k)
data=json.loads((q/trees).read_text())
for k,items in json.loads((here/'edits/additions.json').read_text()).items():data[k]+=items
(q/trees).write_text(json.dumps(data,separators=(',',':'))+'\n')
for k in mods:shutil.copyfile(here/'edits'/Path(k).name,q/k)
for k,v in json.loads((here/'finished.json').read_text()).items():
 assert hashlib.sha256((q/k).read_bytes()).hexdigest()==v,k
print('N finished delta: all output hashes verified.')
