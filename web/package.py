#!/usr/bin/env python3
"""Build a small, content-addressed Cloudflare Pages release from the real Godot export.
Source folders and the export directory are never uploaded. Only the explicit file list
below enters the deployment ZIP. The whole file is verified again after decompression.
"""
from pathlib import Path
import sys,json,math,hashlib,zipfile,gzip,os,shutil
from concurrent.futures import ThreadPoolExecutor
web=Path(__file__).resolve().parent
src=web.parent
out,release=map(lambda p:Path(p).resolve(),sys.argv[1:3])
assert release not in (web,src,out,Path('/')) and release.name not in ('assets','scripts')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((src/'assets/village/Seawall.glb').read_bytes())=='9164e1280728f2ecb0de6b3b47269ec827e95c70358a76065df087d2c63a087e'
files={}
def put(rel,b):
 assert not rel.startswith('/') and '..' not in Path(rel).parts and len(b)<25*1024**2 and rel not in files
 files[rel]=b
 return rel
def content(name,b):
 return put('static/'+name.split('.')[0]+'-'+sha(b)[:16]+'.'+'.'.join(name.split('.')[1:]),b)
def chunk(b):
 gz=gzip.compress(b,compresslevel=5,mtime=0)
 assert gzip.decompress(gz)==b
 return gz,sha(gz),sha(b)
from source_id import source_id
fingerprint=source_id()
assert (out.parent/'source-id.txt').read_text().strip()==fingerprint, 'Sources changed after staging. Rebuild to keep the binary and map together.'
manifest={'version':'0.4.1','source':fingerprint}
for ext in ('wasm','pck'):
 raw=(out/f'game.{ext}').read_bytes()
 assert raw.startswith(b'\0asm' if ext=='wasm' else b'GDPC')
 assert ext!='pck' or (b'kamome_web.gdc' in raw and b'Seawall.glb' in raw and b'smooth_marina_wall' not in raw and b'res://proof/' not in raw and b'res://tests/' not in raw and b'res://tools/' not in raw)
 pieces=[]
 step=6*1024**2
 with ThreadPoolExecutor(max_workers=4) as pool:
  for i,(gz,h,hraw) in enumerate(pool.map(chunk,(raw[i:i+step] for i in range(0,len(raw),step)))):
   parts=put('pkg/'+ext+'-'+h[:20]+'.bin',gz)
   pieces.append([parts,len(gz),min(step,len(raw)-step*i),h,hraw])
 manifest[ext]=[len(raw),pieces]
 print(ext,len(raw),sum(c[1] for c in pieces),'compressed bytes; chunks',len(pieces),flush=True)
 del raw
def village(name):
 return json.loads((src/f'assets/village/{name}.json').read_text())
# Mobile and desktop share start IDs, transforms and surveyed trail records.
def atlas():
 import re
 tr=json.loads(re.search(r'(?m)^const TRAVEL := (\[[^\n]+\])$', (src/'scripts/kamome_web.gd').read_text()).group(1))
 names=json.loads((web/'stops.json').read_text())
 assert tr==list(names) and len(tr)==len(set(tr)), 'Keep named stops synchronized with the Godot browser bridge.'
 scene=(src/'scripts/main_island.gd').read_text()
 def pose(key):
  label=(r'const SPAWN := ' if key=='arrival' else re.escape('"'+key+'"')+r'\s*:\s*\[')
  args=re.search(label+r'Vector3\(([^)]+)\)',scene).group(1)
  x,_,z=map(float,args.split(','))
  return [key,names[key],round(x,2),round(z,2)]
 stops=[pose(k) for k in tr]
 d=village('terrain_contract')
 g=village('groves')
 def point(v):return [round(170-v[0],1),round(365-v[-1],1)]
 def seq(rows):
  line=[]
  for v in rows:
   p=point(v)
   if not line or p!=line[-1]:line.append(p)
  return line
 paths=[]
 def path(rows,style=1):
  pts=seq(rows)
  if len(pts)>1:paths.append([pts,style])
 def many(lines,style=1):
  for v in lines:path(v,style)
 woods=village('woodlane')
 def worn(name,rows):
  edits=[]
  for band in village('byway_wear')['parts']:
   start,end,line=band['first'],band['last'],band['points']
   if name==band['source']:edits.append((start,end,line))
   elif name=='IslandRingRoad' and band['source']=='woodlane':
    edits.append((woods['d']-end,woods['d']-start,line[::-1]))
  if name=='IslandRingRoad':
   for i,j in [(873,969),(979,1019),(1075,1117),(1126,1264)]:
    edits.append((i,j,rows[i:j+1]))
  cursor=0
  for i,j,line in sorted(edits):
   path(rows[cursor:i+1],2)
   path(line,6)
   cursor=j
  path(rows[cursor:],2)
 ring=d['ring_centerline_xyz'][:]
 ring[woods['s']:woods['d']+1]=woods['lane'][::-1]
 worn('IslandRingRoad',ring)
 worn('HeadlandFootpath',d['lighthouse_spur_xyz'])
 for key,line in d['trails'].items():
  if key=='HarborRoad':worn(key,line)
  else:path(line,6 if key in ('ForestPass','ValleyNorth','ReservoirWalk') else 1)
 path(d['port_connector_xyz'],2)
 many(village('lane_walk')['routes'].values(),2)
 many(village('shop_route')['routes'].values(),2)
 many(village('household_lanes'))
 lots=village('lane_settlement')
 many(lots['walks'])
 village_lanes=village('o_lanes')
 for k in ['shortcut','north_join']:path(village_lanes[k])
 for k in ['street','hill']:path(village('woven')[k])
 for line in village('west_headland_routes')['routes'].values():path(line['points'],6)
 mt=village('mountain_route')
 path(mt['centerline'][:mt['visible_end']+1],5)
 path(mt['passage'],2)
 path([[-120.44,136.75],[-115.8,136.28],[-110.7,135.90]],6)
 cove=village('kamome_route_waypoints')
 for k in ['approach','pool_path','camp_entry','forest_curve','store_siding','siding']:path(cove[k],6)
 rail=cove['walk_waypoints']
 path(rail[:42],6)
 path(rail[41:64],5)
 path(rail[63:],6)
 bank=village('school_forest')
 for k in ['approach','crest','spillway']:path(bank[k])
 for k in ['route','side']:path([[-297-q[0],-146-q[2]] for q in village('lower_lane')[k]])
 school=village('hillside_paths')
 for k in ['middle','east','branch']:path(school[k])
 many(school['lanes']);many(school['approaches'])
 path(village('school_toe')['rise'])
 ep=village('kato_walk')
 many(ep['alleys'])
 path(ep['rise']);path(ep['final'])
 hill=village('harbor_ridge_study')
 for k in ['slit','turn','saddle','court','back_lane','court_join']:path(hill[k])
 left_lane=hill.get('left_lane',{})
 if left_lane:
  path(left_lane['axis'])
  many(left_lane['aprons'])
 terrace=hill['terraces']
 assert terrace['version']==10 and len(terrace['plots'])==14
 path(terrace['axis']);path(terrace['bend']);many(terrace['aprons'])
 path([[-2,5],[42,5],[73,5],[73,-17],[105,-17]],2)
 coast=village('coast_walk')
 for leg in coast['loop']+coast['spurs']:path(leg['points'],4 if leg['key']!='cape_wood' else 5)
 path(village('school_grade')['route'],3)
 trees=[point(row[:3])+[round(row[3],1)] for row in g['trees'][::3]+bank['trees'][::4]]
 houses=[point(row['p']) for row in village('hamlets')]+[point(row[:3]) for row in village('dock_homes')]
 houses+=[point([row['x'],row['z']]) for row in lots['lots']+village('woven')['lots']]
 houses+=[point(row[:2]) for row in ep['houses']+ep['upper']]
 blocks=[seq(roof) for roof in terrace['homes']+left_lane.get('homes',[])+school['homes']]
 pools=[[170-x,365-z,w,h,a] for x,z,w,h,a,_ in g['pools'][1:]]
 return dict(stops=stops,shore=seq(d['shore_curve_xz_y_near_minus_0p82']),reservoir=seq(bank['rim']),paths=paths,pools=pools,trees=trees,houses=houses,blocks=blocks)

# Keep the stock engine loader, changing only how its authenticated in-memory
# WASM response is supplied. No global fetch shim, SW, worker or cross-origin CDN.
engine=(out/'game.js').read_text()
old='preloader.loadPromise(`${loadPath}.wasm`, size, true)'
assert engine.count(old)==1
engine=engine.replace(old,'window.Kamome.moduleResponse()')
code=content('engine.js',engine.encode())
put('NOTICE.txt',(src/'LICENSE').read_bytes()+b'\n\n'+(out/'NOTICE.txt').read_bytes())
put('icon.svg',(web/'icon.svg').read_bytes())
css=content('island.css',(web/'island.css').read_bytes())
js=content('island.js',(web/'island.js').read_bytes())
atlas_js=content('atlas.js',('window.KAMOME_ATLAS='+json.dumps(atlas(),separators=(',',':'))+';').encode())
manifest['engine']=code
manifest['bytes']=sum(p[1] for k in ('wasm','pck') for p in manifest[k][1])
put('index.html',(web/'index.html').read_text().replace('@ISLAND_JS@',js).replace('@ISLAND_CSS@',css).replace('@ATLAS_JS@',atlas_js).replace('@DATA@',json.dumps(manifest,separators=(',',':'))).encode())
put('_headers',(web/'headers').read_bytes())
put('404.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>鸟白岛</title><a href="/">回到鸟白岛</a></html>'.encode())
release.mkdir(parents=True,exist_ok=True)
prior=release.parent/(release.name+'.files.json')
if prior.exists():
 for rel,h in json.loads(prior.read_text()).items():
  p=(release/rel).resolve()
  if rel not in files and p.is_relative_to(release) and p.is_file() and sha(p.read_bytes())==h:p.unlink()
for rel,b in files.items():
 p=release/rel;p.parent.mkdir(exist_ok=True,parents=True)
 if not p.exists() or sha(p.read_bytes())!=sha(b):p.write_bytes(b)
assert len(files)<1000 and set(files)=={str(p.relative_to(release)) for p in release.rglob('*') if p.is_file()},'Unrecognized files in deployment directory'
prior.write_text(json.dumps({k:sha(v) for k,v in files.items()},indent=2))
package=release.parent/(release.name+'.zip')
with zipfile.ZipFile(package.with_suffix('.zip.tmp'),'w') as z:
 for k,v in files.items():
  z.writestr(k,v,compress_type=zipfile.ZIP_STORED if k.endswith('.bin') else zipfile.ZIP_DEFLATED)
os.replace(package.with_suffix('.zip.tmp'),package)
with zipfile.ZipFile(package) as z:
 assert z.testzip() is None and 'index.html' in z.namelist()
 print(f'{package}: {len(files)} entries, {package.stat().st_size} bytes; largest file {max(len(v) for v in files.values())} bytes; ZIP SHA256 {sha(package.read_bytes())}')
