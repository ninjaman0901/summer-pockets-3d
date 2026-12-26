extends "res://tests/verify_round_island_walk.gd"
## Production start 23 and a grounded, full-FOV walk, all on one unmodified
## player camera. On an unfocused display this uses the existing offscreen
## input branch so the preview never needs to keep the desktop pointer.
var island:Node
var school:Node3D
var lens:Camera3D
var out:String

func _photo(file:String)->void:
	_expect(player.is_on_floor() and not player.get("is_flying") and is_same(root.get_camera_3d(),lens),"grounded player lens "+file)
	print("PHOTO ",file," school feet ",school.to_local(player.global_position)," eye ",school.to_local(lens.global_position)," FOV ",lens.fov)
	if DisplayServer.get_name()=="headless" or out=="":return
	for frame in range(3):
		await process_frame
		RenderingServer.force_draw(false,1./60.)
	var im:=root.get_texture().get_image()
	_expect(im!=null and im.save_png(out.path_join(file+".png"))==OK,"live render "+file)

func _aim(at:Vector3)->void:
	var v:=school.to_global(at)-lens.global_position
	player.rotation.y=atan2(-v.x,-v.z)
	var pivot:=player.get_node("LookPivot") as Node3D
	pivot.rotation.x=atan2(v.y,Vector2(v.x,v.z).length())

func _run()->void:
	out=OS.get_environment("TABLE_PROOF")
	if out!="":DirAccess.make_dir_recursive_absolute(out)
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	island=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	player=island.get_node("Player")
	school=island.get_node("Landmarks/B03_School")
	lens=player.get_node("LookPivot/Camera3D")
	player.set_process_unhandled_input(false)
	player.photo_mode_changed.emit(true)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	await _wait(26)
	var pose:Array=island.QUAY_STARTS.table
	_expect(player.global_position.distance_to(pose[0])<.08 and absf(lens.fov-pose[2])<.01,"23 startup, no view override")
	await _photo("23-table")
	if "--just-start" not in OS.get_cmdline_user_args():
		player.set("_is_headless",true)
		var p:Vector3=school.to_global(Vector3(8.907,8.03,-11.47))
		_input_key(KEY_W,true)
		var ok:=await _drive_point(p,.096)
		_input_key(KEY_W,false)
		await _wait(8)
		_aim(Vector3(9.550,8.809,-11.49))
		for i in 104:
			await process_frame
		_expect(ok and absf(lens.global_position.y-player.global_position.y-1.65)<.01 and absf(lens.fov-65.)<.01,"ordinary standing eye after taking a step")
		await _photo("standing")
		var q:Vector3=school.to_global(Vector3(8.17,8.03,-9.34))
		_input_key(KEY_W,true)
		ok=await _drive_point(q,.14)
		_input_key(KEY_W,false)
		await _wait(12)
		_aim(Vector3(9.63,8.93,-11.6))
		await _wait(5)
		_expect(ok and absf(lens.fov-65.)<.01,"full view of loft from entry side")
		await _photo("loft")
		# Stop in the aisle where the near stacks separate and the cabinet,
		# score drums, overhead shade and work tables share the B04 eyeline.
		_input_key(KEY_W,true)
		ok=await _drive_point(school.to_global(Vector3(7.987,8.03,-7.907)),.092)
		_input_key(KEY_W,false)
		await _wait(10)
		_aim(Vector3(7.949,9.378,-12.963))
		await _wait(14)
		_expect(ok and absf(lens.fov-65.)<.01,"walk to B04 aisle, no zoom")
		await _photo("B04-aisle")
		_aim(Vector3(4.425,9.526,-9.16))
		await _wait(14)
		await _photo("B05-entry")
		_input_key(KEY_W,true)
		ok=await _drive_point(school.to_global(Vector3(7.859,8.03,-7.179)),.064)
		_input_key(KEY_W,false)
		await _wait(10)
		_aim(Vector3(7.903,9.017,-13.158))
		await _wait(10)
		_expect(ok and absf(lens.fov-65.)<.01,"front edge of crates at B04")
		await _photo("B04-room")
		var stop:Array=island.QUAY_STARTS.loft
		var point:Vector3=stop[0]
		_input_key(KEY_W,true)
		ok=await _drive_point(point,.119)
		_input_key(KEY_W,false)
		await _wait(14)
		_aim(school.to_local(stop[1]))
		await _wait(17)
		_expect(ok and player.global_position.distance_to(point)<.232 and absf(lens.fov-65.)<.01,"walk to the full room view, same as 24")
		await _photo("24-loft")
		_aim(Vector3(6.669,9.341,-10.163))
		await _wait(14)
		await _photo("24-west")
		_input_key(KEY_W,true)
		ok=await _drive_point(school.to_global(Vector3(8.398,8.03,-10.485)),.154)
		_input_key(KEY_W,false)
		await _wait(18)
		_aim(Vector3(8.467,9.415,-4.202))
		await _wait(15)
		_expect(ok and absf(lens.fov-65.)<.01,"turn back to the high window and dust covers")
		await _photo("24-return")
		_expect(longest_air<3 and max_frame_distance<.14,"grounded between photos")
	print("TABLE_CAMERA ",passes,"/",checks)
	quit(0 if passes==checks else 1)
