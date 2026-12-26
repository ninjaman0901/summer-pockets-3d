extends "res://tests/verify_lane_walk.gd"
## Isolated legacy anchor per branch. Real key controls in both directions.
func _run()->void:
	var stage:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(stage)
	await _wait(32)
	player=stage.get_node("Player")
	var route:Dictionary=preload("res://assets/village/coast_walk.json").data
	var outer:=_positions(route.loop[-1].points)
	physics_frame.connect(_sample)
	for line in route.spurs:
		sampling=false
		var positions:=_positions(line.points)
		var joint:=Vector3(line.meet[0],line.meet[1],line.meet[2])
		var index:=_nearest_index(outer,joint)
		positions.append(joint)
		positions.append_array(outer.slice(index+1,index+9))
		player.global_position=positions[0]+Vector3.UP*.135
		player.velocity=Vector3.ZERO
		await _wait(22)
		prior=player.position
		sampling=true
		if not await _leg(line.key+"_from_lane",positions):return
		if not await _leg(line.key+"_to_lane",_back(positions),true):return
	_finish()
