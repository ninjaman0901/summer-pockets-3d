"""Check native route traces and same-pose frame pairs independently of the renderer.
From the project root, run python tools/check_kato_proof.py after capturing all views.
"""
import csv, json, math, re, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
proof = ROOT / 'proof/kato-slope'
check = proof / 'checks'
poses = json.loads((proof / 'poses.json').read_text())
def coordinates(s):
    return tuple(float(number) for number in s.split(','))
def camera(version):
    log = (check / (version+'.log')).read_text()
    floors = {name: coordinates(pos) for name, pos in re.findall(r'^FLOOR (\w+) \S+ \((.*?)\)$', log, re.M)}
    views = {name: (coordinates(pos),coordinates(look),float(fov)) for name,pos,look,fov in
             re.findall(r'^VIEW (\w+) \((.*?)\)->\((.*?)\) vertical_fov=(.*)$',log,re.M)}
    expected = poses + (json.loads((proof / 'additional.json').read_text()) if version=='after' else [])
    if version=='prior':
        expected=[pose for pose in expected if pose[0] in ['terrace','houses','bend','reveal','inside','ridge']]
    assert len(floors)==len(views)==len(expected)
    for name,x,_,z,dx,dy,dz,f in expected:
        eye,look,fov=views[name]
        assert math.dist(eye,(x,floors[name][1]+1.65,z))<.0002
        assert math.dist(look,(x+dx,eye[1]+dy,z+dz))<.0002 and f==fov==65
        frame=proof/version/(name+'.png')
        with frame.open('rb') as data:
            assert data.read(8)==b'\x89PNG\r\n\x1a\n'
            data.seek(16)
            assert struct.unpack('>II',data.read(8))==(1280,720)
    print('OK',version,len(expected),'logged 1280x720 views at local raycast height + 1.65m, matching XZ, orientation and FOV')
    return floors
camera('before')
floors=camera('after')
prior=camera('prior')
print('OK detail sheet: five paired views, same ground-relative eye and FOV; maximum change in Y %.2fmm'%(1000*max(abs(prior[k][1]-floors[k][1]) for k in ['terrace','houses','bend','reveal','inside'])))
def path(key):
    with (check/(key+'.csv')).open() as f:
        rows=list(csv.DictReader(f))
    points=[(float(r['x']),float(r['y']),float(r['z'])) for r in rows]
    assert all(r['grounded']=='true' for r in rows)
    assert all(int(b['tick'])-int(a['tick'])==1 for a,b in zip(rows,rows[1:]))
    peak=max(math.dist(a,b) for a,b in zip(points,points[1:]))
    assert peak<.24 and math.dist(points[0],(40.,1.995,5.))<.03 and math.dist(points[0],points[-1])<.45
    assert 'PASS actual centered ferry spawn (40.0,' in (check/(key+'.log')).read_text()
    threshold=min(math.dist(p,(-329.30,4.66,47.15)) for p in points)
    assert threshold<.45
    print('OK',key,len(points),'consecutive grounded samples including stops; peak displacement %.5fm; closest to threshold %.3fm'%(peak,threshold))
    return points
normal=path('walk')
path('sprint')
path('lower')
for name in ['quay','entry','ridge','junction','lane','uphill','alley','bend','reveal','gate','inside']:
    d=min(math.dist(p,floors[name]) for p in normal)
    assert d<.35,(name,d)
    print('OK',name,'%.3fm from recorded walking trace at closest approach'%d)
print('Note: torii is framed from the opposite verge. It is not a shot on the centreline.')

