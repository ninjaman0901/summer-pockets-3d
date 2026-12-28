"""Check completed desktop evidence and prepare the read-only handoff tables."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from collections import Counter
import csv,json,hashlib,re
P=Path(__file__).resolve().parents[1];B=P/'proof'/'natural-walk';C=B/'checks'
expected={'建筑与地标350项':350,'角色实际站位':350,'位置分区':31,'特殊基座复核':61,'位置复核提示':26,'运行模型清单':140,'路网79段':79}
def rows(tag):
    fn=B/(tag+'.csv')
    data=list(csv.reader(fn.read_text(encoding='utf-8-sig').splitlines()))
    assert len(data)-1==expected[tag] and all(len(r)==len(data[0]) for r in data),tag
    assert not any(t.startswith(('=','@','+')) for r in data for t in r),tag
    return [dict(zip(data[0],r)) for r in data[1:]]
sheets={k:rows(k) for k in expected}
sites=sheets['建筑与地标350项'];body=sheets['角色实际站位']
assert len(set(r['编号'] for r in body))==350
assert all(r['接地']=='1' and r['涉水']=='0' and r['编号']==s['编号'] for r,s in zip(body,sites))
assert [r['编号'] for r in sheets['位置复核提示']]==[r['编号'] for r in sites if r['复核提示']]
assert len({r['资源'] for r in sheets['运行模型清单']})==62
assert [int(r['编号']) for r in sheets['路网79段']]==list(range(1,80))
assert [sum(int(r[k]) for r in sheets['路网79段']) for k in ('复测样点','复测需横移','复测未站定')]==[32450,0,0]
def txt(name):return (C/(name+'.log')).read_text()
def camera(name):return [v for v in txt(name).splitlines() if v.startswith('CAPTURE ')]
assert len(camera('after'))==9 and camera('after')==camera('mat-B')
groups={'familiar':'OpenGL API','launcher':'Assets: ready','ridge-walk':'20/20','ridge-run':'20/20','kato':'20/20','kato-fast':'20/20','coast-a':'19/19','coast-b':'19/19','detour':'31/31','land-farm':'49/49','klinks-new':'34/34','glade-walk':'24/24','glade-run':'22/22','gates':'17/17','school-gate':'6/6','pool':'20/20','campus':'68/68','gate-attic':'25/25','sluice':'20/20','rim-b':'1161 probes, bad=0','water-b':'14/14','shrine':'17/17','beacon-final':'11/11','full-steps':'116/116','estates-e':'15/15','littleshop':'5/5','berm':'samples=828 missing=0','shore-fit':'5/5','walk-C07':'19/19','filled':'32'+'450 lateral=0 flags=0','dry-anchors':'capsules=8948','dry-standing':'350/350','entry-book3':'106/106','walkbook':'CAPTURE heritage','mat-B':'CAPTURE headup','world-final':'CAPTURE bow','water-final':'CAPTURE weir','berm-view':'CAPTURE hut_berm'}
for name,part in groups.items():
    lines=txt(name)
    assert part in lines and not re.search('^(?:SCRIPT ERROR|ERROR|FAIL |ROUTE BLOCKED|SHADER ERROR)',lines,re.M),name
assert len([x for x in txt('source-B').splitlines() if x.endswith(': OK')])==673
assert sum(r['评审理由']!='' for r in sheets['路网79段'])==79
assert len({r['区块'] for r in sites})==30
positions=json.loads((C/'optional-starts.json').read_text())
assert len(positions)==106 and all(x['ok'] for x in positions)
doc=(P/'NATURAL_WALK.md').read_text()
for anchor in re.findall(r'\]\(([^)]+)\)',doc):assert (P/anchor).is_file(),anchor
doc=doc.replace('proof/natural-walk/鸟白岛实机核查.pdf','鸟白岛实机核查.pdf').replace('[8 页实机图](鸟白岛实机核查.pdf)','8 页实机图（鸟白岛实机核查.pdf 单独附送）').replace('](proof/natural-walk/','](')
fn=B/'鸟白岛核查清单.zip'
with ZipFile(fn,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('试玩与核查说明.md',doc)
    for tag in expected:z.write(B/(tag+'.csv'),tag+'.csv')
with ZipFile(fn,'r') as z:
    assert len(z.namelist())==8 and z.testzip() is None
print('Integrity:',len(groups),'selected logs',len(expected),'sheets; optional launches',len(positions),'positions',len(body),'source files 673; 9 matching cameras')
print('Evidence:',Counter(r['证据级别'] for r in sites))
print('Pack:',fn.name,fn.stat().st_size,hashlib.sha256(fn.read_bytes()).hexdigest())
