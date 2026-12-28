from layout import *
F=Field(A,'ground SchoolBanks CampusEntryGround')
zz=read('streets',root)
def savepaths():
 body=dict(middle=zz['trunk'],east=zz['east'],branch=zz['west'],lanes=[zz[k] for k in ('willow','stone','pond','brow','third','first','middle','jetty','beach')],homes=[put(h['pad']) for h in homes.values()],approaches=list(read('doors',root).values()))
 wr('hillside_paths',body);wr('woodland_branch',read('hillside_paths')['branch'])
 lane=read('lower_lane',A);lane['middle_lane']=put(inverse(np.array(zz['trunk'])));wr('lower_lane',lane)
def game():
 import re
 file=P/'scripts/main_island.gd';s=(J/'scripts/main_island.gd').read_text()
 s='\n'.join(l for l in s.splitlines() if '["HillsideStone",' not in l and '["BankRail",' not in l and 'if item[0]=="BankRail"' not in l)+'\n'
 s=s.replace(',"BankRail","HillsideStone"',',"VillageFinishes"')
 # Authoring aids lie on the path. The walking witness always begins the journey from gateexit or pier.
 starts=dict(schoolfork=(-261.66,-209.02,-3.9,-2.5,-10.4),schoolwest=(-269.3,-217.94,-7.6,-1.84,-6.82),schooleast=(-260.33,-217.26,8.55,-2.06,-6.5),schoolreturn=(-238.6,-230.83,-6.,.57,6.),bankfoot=(-284.677,-213.9,7.,.42,.35),steps=(-291.22,-219.91,-1.6,-1.9,-7.5))
 for k,(x,z,a,b,c) in starts.items():
  y=F([[x,z]])[0]+.041
  l='\t"%s":[Vector3(%.5f,%.5f,%.5f),Vector3(%.5f,%.5f,%.5f),68.0],'%(k,x,y,z,x+a,y+1.61+b,z+c)
  if '"'+k+'":' in s:s=re.sub(r'\t"'+k+'":.*',l,s)
  else:s=s.replace('const QUAY_STARTS := {','const QUAY_STARTS := {\n'+l)
 if (A/'VillageFinishes.glb').exists():s=s.replace('\t["HillsideJoinery",','\t["VillageFinishes","res://assets/village/VillageFinishes.glb",Vector3.ZERO],\n\t["HillsideJoinery",')
 file.write_text(s)
 name='scripts/island_atlas.gd';v=(J/name).read_text();old='\troute(new_lanes.east,1.81,Color("f5dfb9"))'
 v=v.replace(old,'''\tfor pad in new_lanes.homes:
\t\tvar shape:=PackedVector2Array()
\t\tfor point in pad:shape.append(xy(point[0],point[1]))
\t\tdraw_colored_polygon(shape,Color("765e50"))
\tfor line in new_lanes.lanes:route(line,1.42,Color("e1cca9"))
\tfor line in new_lanes.approaches:route(line,1.0,Color("c1b49c"))
\troute(new_lanes.east,1.94,Color("ffe9bc"))
\troute(new_lanes.branch,1.94,Color("ffe9bc"))''')
 (P/name).write_text(v)
 name='scripts/walk_exclusion.gd';v=(J/name).read_text();old='\tadd(new_walks.branch,.91)'
 (P/name).write_text(v.replace(old,old+'\n\tadd(preload("res://assets/village/woodland_branch.json").data,.91)\n\tfor k_lane in new_walks.lanes:add(k_lane,.87)\n\tfor k_door in new_walks.approaches:add(k_door,.65)'))
savepaths();game()
