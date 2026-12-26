extends "res://tests/verify_lane_walk.gd"
## Full first-person walk from the real --harbor=quay starting point.
func _run() -> void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	_expect(player.global_position.distance_to(Vector3(-519.8,1.45,-338.66))<.10 and player.is_on_floor() and not player.is_flying,"ordinary quay start")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			var file:=arg.trim_prefix("--trace=")
			if file.is_absolute_path() and file.ends_with(".csv") and not FileAccess.file_exists(file):
				trace=FileAccess.open(file,FileAccess.WRITE)
				if trace:trace.store_line("leg,frame,x,y,z,ground")
	prior=player.global_position
	sampling=true
	physics_frame.connect(_sample)
	var quay:Array[Vector3]=[Vector3(-519.8,1.45,-338.66),Vector3(-575.11,1.45,-338.8)]
	var entry:Array[Vector3]=[quay[-1],Vector3(-575.11,1.46,-336.48),Vector3(-575.03,2.6,-330.73),Vector3(-575.,2.72,-329.45)]
	var hill:Array[Vector3]=[entry[-1],Vector3(-574.72,3.02,-326.84),Vector3(-575.,3.86,-320.),Vector3(-575.29,4.60,-311.32),Vector3(-575.59,5.31,-302.92)]
	var west:Array[Vector3]=[entry[-1],Vector3(-582.42,2.76,-329.16),Vector3(-592.23,2.66,-329.93),Vector3(-602.69,2.66,-329.89)]
	var east:Array[Vector3]=[entry[-1],Vector3(-561.65,2.76,-329.17),Vector3(-553.52,2.73,-329.69),Vector3(-546.23,2.84,-329.60)]
	var out:Array[Vector3]=[east[-1],Vector3(-546.17,1.45,-336.89),Vector3(-546.17,1.45,-338.8),quay[0]]
	if not await _leg("from_quay",quay):return
	if not await _leg("west_access",entry):return
	if not await _leg("up_between_houses",hill):return
	if not await _leg("back_to_junction",_back(hill)):return
	if not await _leg("west_street",west):return
	if not await _leg("west_return",_back(west)):return
	if not await _leg("east_street",east):return
	if not await _leg("east_exit_and_quay_return",out):return
	_finish()
