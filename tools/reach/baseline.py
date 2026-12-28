from pathlib import Path
import os,json
n=Path(__file__).resolve().parents[2];m=Path(os.environ['OLD'])
def js(path,key):return json.loads((path/'tests'/('hillside_'+key+'.json')).read_text())
old=js(m,'cove')
p=js(n,'lasthouse')[:2]+old[1:10]
assert p[-1][0]=="captain's door",p[-1][0]
def save(key,a):
 legs=a+[[x+' return',pts[::-1]] for x,pts in a[::-1]]
 (m/'tests'/('hillside_'+key+'.json')).write_text(json.dumps(legs))
save('oldvisit',p)
f=m/'scripts/main_island.gd'
s=f.read_text()
start=next(line for line in (n/'scripts/main_island.gd').read_text().splitlines() if '"lasthouse":' in line)
s=s.replace('const QUAY_STARTS := {','const QUAY_STARTS := {\n'+start) if '"lasthouse":' not in s else s
f.write_text(s)
