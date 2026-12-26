"""Seat the old north-bank scatter to the final terrain, using *actual* cut banks,
not advisory road widths. Runtime covers the procedural island-wide scatter.
"""
import sys,json
from pathlib import Path
import numpy as np
from seawall_surface import Field,GLB,get,horizontal
BASE=Path(sys.argv[1])/'assets/village'
OUT=Path('assets/village')
old=get(BASE,'lane_plants')
f=Field(OUT)
r=Field(OUT,'')
for asset,parts in [('ground',['CapeRoad']),('LaneGrade',['LaneConcrete']),('ShopGround',['ShopPaving-col']),('SchoolBanks',['SchoolShortcut-col'])]:
    m=GLB(BASE/(asset+'.glb'))
    for g in parts:r.add(g,m.read(g)[m.read(g,'indices')])
new={}
for name,rows in old.items():
    q=np.array(rows,float);xy=q[:,[0,2]]
    x,y,z,t=q.T
    height=f(xy)
    # The first scatter overhung a near-vertical stone face. Keep climbers,
    # not full trees or round white pebbles glued to the retaining wall.
    slope=np.hypot(f(xy+[.184,0])-f(xy-[.184,0]),f(xy+[0,.184])-f(xy-[0,.184]))/.368
    buffer={'trees':.205*t+.44,'shrubs':.65*t+.148,'grass':.3*t+.25,'rocks':.68*t+.13}[name]
    rays=np.arange(14)*2*np.pi/14
    ring=np.c_[np.cos(rays),np.sin(rays)]
    blocked=(r(xy)>-1)|(r(xy[:,None,:]+ring[None,:,:]*buffer[:,None,None]).max(1)>-1)
    old_clearance=y-height
    cliff=slope>{'trees':.98,'shrubs':1.03,'rocks':.934,'grass':.992}[name]
    buried=height<.22
    # No windblown green clumps glued to the facades, stairs or their lower
    # landings. Launch elevations of door traces are derived from the builds.
    for p in get(OUT,'settled'):
        if not p['id'].startswith('La'):continue
        for pt in p['walk']:
            blocked|=(np.linalg.norm(xy-horizontal(pt),axis=1)<.9+buffer)
    remove=blocked|cliff|buried
    sink={'trees':np.maximum(.19,.094*t)+slope*.145,'shrubs':.114*t,'grass':.055*t,'rocks':t*.115}[name]
    q[:,1]=height-sink
    new[name]=q[~remove].round(4).tolist()
    print(name,'screened',len(q),'path',blocked.sum(),'oversteep',cliff.sum(),'retained',len(new[name]))
(OUT/'lane_plants.json').write_text(json.dumps(new,separators=(',',':'))+'\n')
