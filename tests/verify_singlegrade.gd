extends "res://tests/verify_round_island_walk.gd"
## Standalone regression against the live entrypoint. Only keyboard motion and
## heading, no position writes, detached camera or special collision mode.
var school:Node3D
var eye:Camera3D
var stage:Node3D
var guard_steps:=0
var ungrounded:=0
var lastpos:Vector3
var peak:=0.
var climbing_during_descent:=0.
var check_downhill:=false
var trace:FileAccess
var pics:=OS.get_environment("GRADE_PHOTOS")
var photo_count:=0

func _sample()->void:
	var here:=player.global_position
	guard_steps+=1
	if not player.is_on_floor():
		ungrounded+=1
		if ungrounded<=9:print("UNSUPPORTED ",school.to_local(here)," step=",here-lastpos)
	peak=maxf(peak,here.distance_to(lastpos))
	if check_downhill:climbing_during_descent=maxf(climbing_during_descent,here.y-lastpos.y)
	if trace:
		var p:=school.to_local(here)
		trace.store_line("%d,%.5f,%.5f,%.5f,%d"%[guard_steps,p.x,p.y,p.z,int(player.is_on_floor())])
	lastpos=here

func _shot(title:String,turn:float,tilt:float)->void:
	if pics.is_empty():return
	player.rotation.y=0.
	var d:=deg_to_rad(turn)
	var aim:Vector3=school.global_basis*Vector3(sin(d),0.,-cos(d))
	player.rotation.y=atan2(-aim.x,-aim.z)
	player.get_node("LookPivot").rotation.x=deg_to_rad(tilt)
	await _wait(3)
	var before:=player.position
	player.photo_mode_changed.emit(true)
	RenderingServer.render_loop_enabled=true
	for i in range(4):await RenderingServer.frame_post_draw
	var frame:=root.get_texture().get_image()
	var path:=pics.path_join(title+".png")
	var ok:bool=eye==root.get_camera_3d() and player.is_on_floor() and not player.is_flying and absf(eye.fov-65.)<.01 and absf(eye.global_position.y-player.global_position.y-1.65)<.007 and before.distance_to(player.position)<.01
	_expect(ok and frame.save_png(path)==OK,"player-eye photo "+title)
	print("PHOTO ",title," feet ",school.to_local(player.position)," eye ",school.to_local(eye.global_position)," yaw ",turn," pitch ",tilt)
	photo_count+=1
	RenderingServer.render_loop_enabled=false
	player.photo_mode_changed.emit(false)

func _walk(label:String,points:Array,run:=false,precision:=.17)->bool:
	var walk: Array[Vector3]=[]
	for pt in points:
		walk.append(school.to_global(Vector3(pt[0],0.,pt[1])))
	var before:=travelled
	var p:=player.position
	var ok:=true
	_input_key(KEY_SHIFT,run)
	_input_key(KEY_W,true)
	for i in walk.size():
		if not await _drive_point(walk[i],precision if i==walk.size()-1 else .245):
			ok=false
			break
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(10)
	print("LEG ",label," distance=",travelled-before," drop=",p.y-player.position.y," at=",school.to_local(player.position))
	_expect(ok and player.is_on_floor() and not player.is_flying,label)
	return ok

func _quit_test()->void:
	print("POOL_GRADE ",passes,"/",checks," steps=",guard_steps," distance=",travelled," max_move=",peak," airborne=",ungrounded," reverse_step=",climbing_during_descent," photos=",photo_count)
	quit(0 if checks==passes else 3)

func _from_shop()->void:
	var route:=_positions(preload("res://assets/village/school_grade.json").data.route)
	var guidance=stage.get_node("SchoolAscent")
	_expect(guidance.guiding and guidance.route.size()==route.size(),"one G route: shop through lower homes, never an old spur")
	var ok:=await _go(route,true)
	_expect(ok,"entire shop route on actual controls")
	if ok:
		_expect(await _school_gate(school),"open from outside by E")
		await _walk("walk into school",[[-8.35,19.28],[-8.35,17.07]])
	_expect(peak<.158 and ungrounded<=8,"continuous shop to gate, no teleport")
	_quit_test()

func _run()->void:
	stage=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(stage)
	player=stage.get_node("Player")
	school=stage.get_node("Landmarks/B03_School")
	eye=player.get_node("LookPivot/Camera3D")
	if not pics.is_empty():
		DirAccess.make_dir_recursive_absolute(pics)
		player.set_process_unhandled_input(false)
		RenderingServer.render_loop_enabled=false
	await _wait(24)
	var logs:=OS.get_environment("GRADE_TRACE")
	if not logs.is_empty():
		trace=FileAccess.open(logs,FileAccess.WRITE)
		trace.store_line("physics_frame,x,y,z,grounded")
	lastpos=player.global_position
	physics_frame.connect(_sample)
	_expect(player.is_on_floor() and not player.is_flying,"official grounded launch")
	if "--harbor=schoolwalk" in OS.get_cmdline_user_args():
		await _from_shop()
		return
	if "--harbor=pooldescent" in OS.get_cmdline_user_args():
		_expect(eye==root.get_camera_3d() and absf(eye.fov-65.)<.01,"normal 20 lens")
		await _shot("20_from_turn",-96.85,-9.6)
		if not await _walk("step to reported seam",[[-9.1496,31.8425]],false,.055):
			_quit_test()
			return
		await _shot("01_pool_report",-49.4,-4.22)
		await _shot("01b_toe",-51.3,-14.7)
		if not await _walk("step to reported unwanted branch",[[-13.9613,31.8184]],false,.055):
			_quit_test()
			return
		await _shot("02_forest_report",64.23,-3.68)
		await _shot("02b_footing",59.75,-14.36)
		await _shot("02c_gate_trees",57.25,8.84)
		if not await _walk("past chamfer to first house",[[-16.8,31.24],[-19.4,31.3]]):
			_quit_test()
			return
		await _shot("03_wall_and_houses",-94.,-5.6)
		await _shot("04_chamfer_return",63.,6.95)
		await _walk("past house two to long wall",[[-26.4,31.3],[-31.65,31.27]])
		await _shot("05_long_wall",76.,6.8)
		await _shot("06_village",-108.,-8.1)
		_expect(ungrounded==0 and peak<.103,"ordinary walk over both reported locations")
		_quit_test()
		return
	_expect("--harbor=campus" in OS.get_cmdline_user_args() or "--harbor=gateexit" in OS.get_cmdline_user_args(),"15 or 22 school yard")
	if "--harbor=gateexit" in OS.get_cmdline_user_args():
		_expect(eye.fov==65. and stage.get_node("SchoolAscent").marker==11,"22 starts within E range at normal eye")
		await _shot("22_inside",187.125,-12.9)
	if not await _walk("start at yard to door handle",[[-8.35,18.47]]):
		_quit_test()
		return
	var gate=stage.get_node("Landmarks/CampusVerge/SchoolGate")
	_expect(not gate.open and stage.get_node("SchoolAscent").marker==11,"physical closed gate and E interaction")
	_input_key(KEY_E,true)
	await _wait(2)
	_input_key(KEY_E,false)
	await _wait(77)
	_expect(gate.open,"actual gate swings open")
	if not await _walk("leave the gate",[[-8.35,20.0]]):
		_quit_test()
		return
	await _shot("07_gate_out",189.4,-13.8)
	var start:=player.position
	var distance:=travelled
	check_downhill=true
	if not await _walk("one continuous right bend",[[-8.35,22.56],[-8.35,23.6],[-8.55,25.3],[-9.19,27.1],[-10.55,29.0],[-12.38,30.3],[-14.22,30.99],[-15.82,31.15],[-19.387,31.19]]):
		_quit_test()
		return
	_expect(player.position.x-start.x>10.4 and player.position.z-start.z< -10.3,"outward first, then visitor right along pool")
	check_downhill=false
	if not await _walk("first doorway",[[-19.387,33.75]]):
		_quit_test()
		return
	await _shot("08_first_door_return",65.5,11.65)
	var run_len:=travelled-distance
	print("REAL_GATE_FIRST ",run_len," drop=",start.y-player.position.y)
	_expect(run_len>19.8 and run_len<22.8 and start.y-player.position.y>3.82 and start.y-player.position.y<4.36 and climbing_during_descent<.0015,"no uphill lip on gradual gate descent")
	if not await _walk("second entrance",[[-19.4,31.17],[-26.396,31.17],[-26.396,34.92]]):
		_quit_test()
		return
	if not await _walk("third entrance",[[-26.4,31.3],[-34.26,31.3],[-34.26,34.48]]):
		_quit_test()
		return
	if not await _walk("round residential corner to middle street",[[-34.26,31.3],[-43.32,31.35],[-44.56,31.87],[-45.69,32.36],[-46.85,34.0],[-47.4,36.4],[-47.06,39.6],[-46.62,41.92],[-41.56,42.23],[-41.56,43.23]],true):
		_quit_test()
		return
	if not await _walk("back through houses",[[-41.56,42.23],[-33.4,42.55],[-24.0,42.94],[-24.15,39.85],[-24.23,37.5],[-24.07,34.16],[-24.1,31.29]],true):
		_quit_test()
		return
	if not await _walk("return uphill through same gate",[[-19.38,31.2],[-15.82,31.15],[-14.22,30.99],[-12.38,30.3],[-10.55,29.0],[-9.19,27.1],[-8.55,25.3],[-8.35,23.6],[-8.35,21.1],[-8.35,17.65]],true):
		_quit_test()
		return
	_expect(ungrounded==0 and peak<.115,"zero airborne frames and no artificial movement")
	_quit_test()

