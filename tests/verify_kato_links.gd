extends "res://tests/verify_p1_walkabout.gd"
## Independent entry tests on the same loaded island; each group begins and
## ends with a full normal walk. These are NOT counted as the unbroken walk.
const ROUTES=preload("res://assets/village/kato_walk.json")
func _pair(label:String,p:Array[Vector3],fast:=false)->void:
	player.position=p[0]+Vector3.UP*.19
	player.velocity=Vector3.ZERO
	await _wait(26)
	if not await _leg(label,p,fast,.45):
		for i in player.get_slide_collision_count():
			var hit:=player.get_slide_collision(i)
			print("HIT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
		return
	p.reverse()
	await _leg("back "+label,p,fast,.45)
func _run()->void:
	map_data=DATA.data
	island=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(island)
	await _wait(32)
	player=island.get_node("Player")
	var s:Dictionary=ROUTES.data
	physics_frame.connect(_check_floor)
	var focus:="--near" in OS.get_cmdline_user_args()
	if not focus:
		await _pair("main port walk",_positions(s.rise))
		await _pair("three-tier lookout",_positions(s.scenic))
		var fork:=_positions(map_data.trails.SchoolLane)
		await _pair("western village side lane",fork.slice(54,107),false)
		var valley:=_positions(map_data.trails.ValleyRoad)
		await _pair("real merging junction",valley.slice(36,68),false)
		await _pair("north T to reservoir",_positions(map_data.trails.ValleyNorth).slice(0,26),false)
		var east:=_positions(map_data.trails.CountryRoad)
		await _pair("original CountryRoad including the section under former flyover",east,true)
		await _pair("hill path and end bend",_positions(s.final),false)
	for i in s.alleys.size():
		await _pair("side %d"%i,_positions(s.alleys[i]))
	print("KATO_LINKS ",passes,"/",checks," walked_m=",travelled," frames=",frames," longest_air=",longest_air," max_frame_m=",max_frame_distance)
	quit(0 if passes==checks else 1)

func _check_floor()->void:
	if Input.is_physical_key_pressed(KEY_W) and not player.is_on_floor() and air<2:
		print("STEP lost contact at ",player.global_position)
