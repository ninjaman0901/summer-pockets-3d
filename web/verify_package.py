#!/usr/bin/env python3
"""Read-only integrity and scope guard for the published ZIP (Python 3.10+).
Checks the binary contents rather than trusting only the list of outer ZIP members.
"""
import sys,re,zipfile,gzip,hashlib,json,struct,os,pathlib
from pathlib import Path
if not __debug__:raise SystemExit('Run the verifier with assertions enabled.')
package=Path(sys.argv[1])
sha=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(package) as z:
 assert not z.testzip()
 names=z.namelist()
 assert len(names)==len(set(names))<=1000
 assert all(i.file_size<25*1024*1024 for i in z.infolist())
 assert all(re.fullmatch(r'(index\.html|_headers|404\.html|icon\.svg|NOTICE\.txt|static/(?:engine|atlas|island)-[a-f0-9]{16}\.(?:css|js)|pkg/(?:pck|wasm)-[a-f0-9]{20}\.bin)',f) for f in names),names
 html=z.read('index.html').decode()
 manifest=json.loads(re.search('<script type="application/json" id="manifest">([^<]+)</script>',html).group(1))
 assert manifest['version']=='0.4.1' and re.fullmatch('[a-f0-9]{64}',manifest['source'])
 assert '<title>鸟白岛 · 海岬漫游 · v0.4.1</title>' in html and 'v0.3' not in html
 from source_id import source_id
 assert source_id()==manifest['source'], 'This release does not match the current source tree.'
 print('RELEASE',manifest['version'],'source SHA256',manifest['source'])
 expected=set(p[0] for kind in ('pck','wasm') for p in manifest[kind][1])
 assert expected=={f for f in names if f.startswith('pkg/')}
 assert manifest['bytes']==sum(z.getinfo(p).file_size for p in expected)
 assert b'Visual Arts Co., Ltd.' in z.read('NOTICE.txt')
 for name in names:
  if not name.startswith('static/'):continue
  assert name in html
  assert sha(z.read(name))[:16] in name
 print('ZIP',len(names),'files, largest',max(i.file_size for i in z.infolist()),'bytes, SHA256',sha(package.read_bytes()))
 for kind in ['wasm','pck']:
  length,parts=manifest[kind]
  b=bytearray()
  for name,n,size,h,hr in parts:
   v=z.read(name)
   assert len(v)==n and sha(v)==h
   raw=gzip.decompress(v)
   assert len(raw)==size and sha(raw)==hr
   b.extend(raw)
  assert len(b)==length
  if len(sys.argv)>2: assert sha(b)==sha((Path(sys.argv[2])/('game.'+kind)).read_bytes())
  print(kind,len(parts),'validated chunks;',len(b),'bytes, SHA256',sha(b))
  if kind=='wasm':
   assert b[:8]==b'\0asm\x01\0\0\0'
   continue
  magic,fmt,major,minor,patch,flags,base=struct.unpack_from('<4sIIIIIQ',b)
  assert (magic,fmt,major,minor,patch,flags)==(b'GDPC',2,4,4,1,0)
  count=struct.unpack_from('<I',b,96)[0];cur=100
  inventory=[]
  for i in range(count):
   n=struct.unpack_from('<I',b,cur)[0];cur+=4
   name=b[cur:cur+n].rstrip(b'\0').decode();cur+=n
   offset,size,md5,flags=struct.unpack_from('<QQ16sI',b,cur);cur+=36
   assert not flags and base+offset+size<=len(b)
   assert name not in inventory
   assert name.startswith(('assets/','.godot/','lighting/','scripts/','scenes/','project.binary')),name
   assert not re.search(r'(?:smooth_marina_wall|source_blender|\.env|\.key|\.gd$|\.py$|\.log$|\.blend$|\.wav$|\.ogg$|\.mp3$|\.mkv$|\.mp4$|\.pdf$|\.png$|\.jpe?g$)',name,re.I),name
   assert not name.startswith('.godot/editor/') and '..' not in Path(name).parts
   assert Path(name).suffix in {'.scn','.cfg','.ctex','.bin','.import','.json','.dat','.gdshader','.gdshaderinc','.remap','.binary','.gdc'},name
   assert hashlib.md5(memoryview(b)[base+offset:base+offset+size]).digest()==md5, name
   inventory.append(name)
  for key in ['scripts/kamome_web.gdc','scripts/player_controller.gdc','scripts/main_island.gdc','scripts/school_ascent.gdc','assets/village/Seawall.glb.import','assets/village/ground.glb.import','assets/village/B03_School.glb.import','assets/landmarks/berth.glb.import','assets/village/leaf_ink.dat','assets/village/tide_distance.dat','assets/village/cape_litter.dat']:
   assert key in inventory,key
  assert all(k not in b for k in [b'/home/',b'/private/tmp/',b'/workspace/',b'res://tests/',b'res://proof/',b'res://tools/'])
  for model in ['HarborRidgeStudy','PortTerrace','WestClinic','KamomeCove','KatoResidence','SouthReach','C02_Dam','C07_Hideout','CapeForest','MarinCanteen','CapeShrineHall','CapeLanding']:
   assert 'assets/village/'+model+'.glb.import' in inventory,model
   assert any(f.startswith('.godot/imported/'+model+'.glb-') and f.endswith('.scn') for f in inventory),model
  for script in ['marin_access','shrine_lattice','cape_landing','school_yard_trim','pool_restroom_trim']:
   assert 'scripts/'+script+'.gdc' in inventory,script
  for tex in ['CampGrounded_camp_woven','CampGrounded_camp_mineral','CampGrounded_camp_timber','YoungBoar_Bristle grain','WestOrchard_WestBotanyInk']:
   for fmt in ['etc2','s3tc']:
    assert any(f.startswith('.godot/imported/'+tex+'.png-') and f.endswith('.'+fmt+'.ctex') for f in inventory),(tex,fmt)
  print('Godot 4.4.1 runtime inventory:',count,'entries; no development / excluded media paths. Wall, school, harbor, bridge, player, interaction present.')
print('PASS')
