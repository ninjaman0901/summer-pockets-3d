"""Keep active pre-existing rest-stop (spring, cairn, nest) and lower woodland.
No old summit/stonework remains underneath the clearing. Uses the same local
Grove generator and source assets, not a seek-and-hide script at runtime."""
from pathlib import Path
import os,sys
l=Path(os.environ['AO_SOURCE']);p=Path('.').resolve()
assert l.resolve()!=p and (l/'assets/village/mountain_route.json').exists()
g=Path('tools/build_mountain_grove.py').read_text()
g=g.replace('(asset/"mountain_route.json")',repr(l/'assets/village/mountain_route.json').replace('PosixPath','Path'))
g=g.replace('\nopening()\ngrove()','\ngrove()')
g=g.replace('        trail_tree(s,d,h,w,label)','        if i not in [26,27] and s<169:trail_tree(s,d,h,w,label)')
g=g.replace('        stone_cluster(at(s,d),r(.473,.757))','        if s<104 or 141<=s<168:stone_cluster(at(s,d),r(.473,.757))')
g=g.replace('while s<193.5:', 'while s<165.5:')
g=g.replace('            open_face=', '            if 114.1<s<140:continue\n            open_face=')
g=g.replace('    batch.finish()', '    if batch.v:batch.finish()')
g=g.replace('print("Computing contact and clearance")', '''features["trees"].insert(0,{"id":"OldCrown","p":[-96.50,43.68,110.85],"radius":.56,"h":9.0})
features["alcove"]=[-98.65,43.68,110.85]
features["eyes"].update(canopy=[-109.,42.65,110.3,-96.5,47.5,110.85],
    alcove=[-101.55,43.55,110.6,-98.65,44.15,110.85],
    old_fork=[-104.,43.2,109.9,-96.5,46.5,110.85],
    clearing_return=[-90.,43.31,111.2,-127.95,43.85,111.8])
print("Computing contact and clearance")''')
exec(compile(g,"tools/build_mountain_grove.py","exec"),globals())
