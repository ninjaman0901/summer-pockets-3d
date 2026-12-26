extends "res://tests/verify_round_island_walk.gd"
## Exercise the actual player, HUD and optical cameras. Use a focused graphical window
## for M/H/F and pointer checks. Headless can only validate the navigation subset.

func tap(k:Key) -> void:
	_input_key(k,true)
	await _wait(2)
	_input_key(k,false)
	await _wait(4)

func _run() -> void:
	var scene:=load(String(ProjectSettings.get_setting("application/run/main_scene"))) as PackedScene
	var island:=scene.instantiate()
	root.add_child(island)
	await _wait(30)
	player=island.get_node("Player")
	var viewpoint:=root.get_camera_3d()
	var home:=player.position
	if DisplayServer.get_name()!="headless":
		var atlas:=island.find_child("IslandAtlas",true,false)
		_expect(Input.mouse_mode==Input.MOUSE_MODE_CAPTURED,"normal mouse capture")
		await tap(KEY_M)
		_expect(atlas.visible,"M opens atlas")
		await tap(KEY_T)
		await tap(KEY_L)
		_expect(island.get_node("CapeLight").time_of_day==0 and root.get_camera_3d()==viewpoint,"atlas blocks time and lookout")
		await tap(KEY_M)
		_expect(not atlas.visible,"M closes atlas")
		await tap(KEY_H)
		_expect(player.is_photo_mode,"H opens photo mode")
		await tap(KEY_H)
		_expect(not player.is_photo_mode,"H closes photo mode")
	await tap(KEY_L)
	var lookout:=root.get_camera_3d()
	print("Lookout ",lookout.get_path()," ",lookout.global_position)
	_expect(viewpoint!=lookout and not player.is_physics_processing(), "L enters overlook, disables feet")
	_input_key(KEY_W,true)
	await _wait(15)
	_input_key(KEY_W,false)
	_expect(player.position.distance_to(home)<.01,"W in lookout doesn't move feet")
	for val in [1,2,0]:
		await tap(KEY_T)
		_expect(island.get_node("CapeLight").time_of_day==val and root.get_camera_3d()==lookout,"T time cycle "+str(val))
	var where:=lookout.global_position
	await tap(KEY_L)
	var gallery:=root.get_camera_3d()
	print("Gallery ",gallery.get_path()," ",gallery.global_position)
	_expect(gallery!=viewpoint and where.distance_to(gallery.global_position)>1.0,"L switches to gallery")
	await tap(KEY_L)
	_expect(root.get_camera_3d()==viewpoint and player.is_physics_processing() and player.position.distance_to(home)<.1, "L restores walking camera")
	await tap(KEY_L)
	await tap(KEY_ESCAPE)
	_expect(root.get_camera_3d()==viewpoint and player.is_physics_processing(), "escape back to ground")
	await tap(KEY_L)
	if DisplayServer.get_name()!="headless" and Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	await tap(KEY_V)
	_expect(root.get_camera_3d()==viewpoint and player.is_flying and player.position.y>300,"overview from L")
	if DisplayServer.get_name()=="headless":
		player.request_flight_toggle()
		await _wait(12)
	else:
		await tap(KEY_F)
	_expect(not player.is_flying and player.position.distance_to(home)<.2 and player.is_on_floor(),"overview safety return")
	if DisplayServer.get_name()!="headless":
		await tap(KEY_L)
		await tap(KEY_F)
		_expect(root.get_camera_3d()==viewpoint and player.is_flying,"flight from lookout")
		await tap(KEY_F)
		await _wait(10)
		_expect(not player.is_flying and player.is_on_floor(),"flight ends")
	_expect(await _go([DOCK+Vector3(-2,0,0),DOCK],false),"feet responsive after views")
	print("CAPE_CONTROLS ",passes,"/",checks," ",DisplayServer.get_name())
	quit(0 if checks==passes else 1)
