extends "res://tests/verify_lane_walk.gd"
## Starting at the west bay fork (29), use the upper village street in one
## direction, the original lower cape road in the other. No position changes.
func _run()->void:
	var world:Node=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	var route:Dictionary=preload("res://assets/village/lane_walk.json").data.routes
	var west:=_positions(route.west)
	var ridge:=_positions(route.ridge)
	var east:=_positions(route.east)
	var cape:=_positions(preload("res://assets/village/terrain_contract.json").data.trails.CapeRoad)
	var lower:=cape.slice(_nearest_index(cape,east[-1]),_nearest_index(cape,west[0])+1)
	var start:=player.position
	_expect(start.distance_to(west[0])<.10 and player.is_on_floor() and not player.is_flying,"real west bay fork start 29")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			trace=FileAccess.open(arg.trim_prefix("--trace="),FileAccess.WRITE)
			trace.store_line("name,frame,x,y,z,grounded")
	prior=start
	sampling=true
	physics_frame.connect(_sample)
	if not await _leg("west_up",west,true):return
	if not await _leg("ridge_torii_turn",ridge,true):return
	if not await _leg("east_down",east,true):return
	if not await _leg("lower_cape_road",lower,true):return
	_expect(player.position.distance_to(start)<.34 and longest_air==0,"returned via separate low road")
	_finish()
