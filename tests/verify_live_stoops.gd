extends "res://tests/verify_round_island_walk.gd"
## Start once at the foot of each individual building entrance. Only walk using
## the real controller up to and back from the sill. This is not an interior test.
var inside_test:=false
var air_ticks:=0
var peak_drop:=0.
var prior_y:=0.
func _physics_process(_delta:float)->bool:
	if not inside_test:return false
	if not player.is_on_floor():
		air_ticks+=1
		if air_ticks<3:print("UNSUPPORTED ",player.global_position," velocity ",player.velocity)
	peak_drop=maxf(peak_drop,absf(player.global_position.y-prior_y))
	prior_y=player.global_position.y
	return false
func _go(points:Array[Vector3],_sprint:bool)->bool:
	_input_key(KEY_W,true)
	for p in points:
		if not await _drive_point(p,.19):
			for j in player.get_slide_collision_count():
				var c:=player.get_slide_collision(j)
				print("CONTACT ",c.get_collider().get_path()," ",c.get_position()," n=",c.get_normal())
			_input_key(KEY_W,false)
			return false
	_input_key(KEY_W,false)
	await _wait(8)
	return true
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	var input:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://proof/episode-lane/stoops.json"))
	var restrict:Array=[]
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--only="):restrict=Array(arg.trim_prefix("--only=").split(","))
	for label:String in input:
		if restrict and label not in restrict:continue
		var path:=_positions(input[label])
		var bottom:=path[0]
		var porch:=path[-1]
		player.global_position=bottom+Vector3.UP*.19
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
		_expect(up and down and player.is_on_floor() and not player.is_flying and _horizontal(high-porch).length()<.36 and absf(high.y-porch.y)<.198 and _horizontal(back-bottom).length()<.38 and absf(back.y-start.y)<.26 and air_ticks==0, "%s up=%s down=%s air=%d dy=%.4f target=%s foot=%s top=%s return=%s"%[label,up,down,air_ticks,peak_drop,porch,start,high,back])
	print("STOOPS ",passes,"/",checks," frames ",frames," length ",travelled," unsupported ",longest_air," max_tick ",max_frame_distance)
	quit(0 if passes==checks and checks>0 else 1)
