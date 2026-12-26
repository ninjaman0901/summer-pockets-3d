extends "res://tests/verify_lane_walk.gd"
## Full first-person walk from the real --harbor=alley starting point.
func _run() -> void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	_expect(player.global_position.distance_to(Vector3(-562.02,21.60,-271.95))<.10 and player.is_on_floor() and not player.is_flying,"ordinary alley start")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			var file:=arg.trim_prefix("--trace=")
			if file.is_absolute_path() and file.ends_with(".csv") and not FileAccess.file_exists(file):
				trace=FileAccess.open(file,FileAccess.WRITE)
				if trace:trace.store_line("leg,frame,x,y,z,ground")
	prior=player.global_position
	sampling=true
	physics_frame.connect(_sample)
	var enter:Array[Vector3]=[Vector3(-562.02,21.6,-271.95),Vector3(-562,21.6,-269)]
	var gate:Array[Vector3]=[enter[-1],Vector3(-562.18,22.15,-266.47),Vector3(-564.55,22.4,-265.42),Vector3(-564.65,22.62,-264.35),Vector3(-564.5,23.15,-262.),Vector3(-564.25,23.60,-259.8),Vector3(-564.18,23.60,-258.5)]
	var left:Array[Vector3]=[enter[-1],Vector3(-562,22.71,-264),Vector3(-562,23.6,-260),Vector3(-562,23.6,-258.4)]
	if not await _leg("enter_alley",enter):return
	if not await _leg("right_through_gate",gate):return
	if not await _leg("return_through_gate",_back(gate)):return
	if not await _leg("left_without_gate",left):return
	if not await _leg("return_from_left",_back(left)):return
	if not await _leg("exit_alley",_back(enter)):return
	_finish()
