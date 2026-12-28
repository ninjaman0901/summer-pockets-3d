extends "res://tests/verify_live_stoops.gd"
## Separate starts outside each group. Each approach, entry and return is
## continuously walked. Report yard faces separately from doors with interiors.
func _route(id:String,coords:Array,space:Node3D=null)->void:
	var path:=_positions(coords)
	if space:
		for i in range(path.size()):path[i]=space.to_global(path[i])
	var bottom:=path[0]
	var end:=path[-1]
	player.global_position=bottom+Vector3.UP*.175
	player.velocity=Vector3.ZERO
	await _wait(34)
	var start:Vector3=player.global_position
	air_ticks=0
	peak_drop=0.
	prior_y=start.y
	inside_test=true
	var up:=await _go(path,false)
	var high:=player.global_position
	var down:=false
	if up:
		path.reverse()
		down=await _go(path,false)
	inside_test=false
	var back:=player.global_position
	_expect(up and down and player.is_on_floor() and not player.is_flying and _horizontal(high-end).length()<.36 and absf(high.y-end.y)<.30 and _horizontal(back-bottom).length()<.38 and absf(back.y-start.y)<.29 and air_ticks==0,"%s up=%s down=%s air=%d dy=%.4f target=%s foot=%s turn=%s return=%s"%[id,up,down,air_ticks,peak_drop,end,start,high,back])
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	var kato:=world.get_node("Landmarks/A02_Kato") as Node3D
	var porch:Array=[[7.5,0,2.20],[5.0,0,2.4],[2.80,0,2.95]]
	var room:Array=[[1.15,.45,3.10],[-.30,.46,3.15],[-.75,.46,2.10],[-1.10,.46,4.35]]
	await _route("kato.living",porch+room,kato)
	room.reverse()
	var to_shed:Array=[[1.15,.45,3.1],[2.8,0,2.95],[2.86,0,4.85],[2.86,0,5.46],[3.16,0,6.35],[3.03,0,7.02],[2.28,0,7.11],[.62,0,7.08],[-6.08,0,6.95],[-6.08,0,-3.635],[-5.82,0,-3.68],[-5.575,.025,-3.887],[-5.37,.065,-4.033],[-4.89,.20,-4.06],[-4.,.258,-4.06],[-4.,.44,-5.20],[-4.,.44,-6.6]]
	await _route("kato.shed",porch+to_shed,kato)
	await _route("C07", [[-120.2,35.42,136.8],[-118.4,35.56,136.5],[-114.5,35.75,136.2],[-110.6,36.05,135.9],[-108.5,36.05,135.8],[-106.2,36.05,135.3]])
	await _route("C05",[[0.,0.,1.20],[0.,0.,-.70],[1.15,0.,-6.60],[1.15,0.,-7.2],[1.15,.84,-9.2],[1.15,.86,-10.8],[.85,.86,-12.6]],world.get_node("Landmarks/C05_Shrine/CapeShrineHall"))
	await _route("B02",[[-1.,0.,3.80],[-1.,.04,2.2],[-1.,.04,.80],[-.95,.04,-1.8],[-.95,.04,-3.40]],world.get_node("Landmarks/B02_Shop"))
	await _route("tower.annex",[[3.32,.08,1.85],[3.32,.08,.65],[3.15,.08,-.55],[2.25,.08,-1.53],[.2,.08,-1.53],[-2.60,.08,-.80]],world.get_node("Landmarks/A04_Lighthouse"))
	await _route("A03",[[2.,0.,9.],[2.,0.,7.8],[2.,0.,5.92],[2.,0.,3.91],[2.,0.,2.04],[2.,0.,.95]],world.get_node("Landmarks/NaruseCourt"))
	var hallway:Array=[[8.66,.01,.6],[8.66,.46,-1.6],[8.66,.46,-4.5],[8.66,.46,-10.9]]
	var music:Array=[[13.65,.46,-10.9],[13.65,.46,-7.],[18.10,.46,-6.9],[13.65,.46,-7.],[13.65,.46,-10.90],[6.15,.46,-10.9],[6.15,.46,-12.80],[11.15,1.93,-12.8],[11.15,1.93,-14.34],[6.15,3.4,-14.34],[6.15,3.4,-10.90],[24.45,3.40,-10.9],[24.45,3.40,-6.90],[31.2,3.40,-6.9]]
	var school:=world.get_node("Landmarks/B03_School") as Node3D
	await _route("B03.class",hallway+[[-2.85,.46,-10.9],[-2.85,.46,-7.],[-7.05,.46,-7.]],school)
	await _route("B03.music",hallway+music,school)
	await _route("Se00",[[-245.45,1.45,-318.6],[-245.45,1.45,-317.2],[-245.45,1.45,-315.20]])
	await _route("Se01",[[-251.50,1.45,-318.6],[-251.50,1.45,-317.2],[-251.5,1.45,-315.]])
	var links:Array=preload("res://assets/village/household_lanes.json").data
	for i in range(links.size()):await _route("Household.%d"%i,links[i])
	print("REGIONAL_LOOPS ",passes,"/",checks," frames ",frames," length ",travelled," unsupported ",longest_air," max_tick ",max_frame_distance)
	quit(0 if passes==checks and checks>0 else 1)
