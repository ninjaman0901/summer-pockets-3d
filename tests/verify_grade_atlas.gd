extends SceneTree

func _initialize() -> void:
	verify.call_deferred()

func press(keycode:int) -> void:
	for down in [true,false]:
		var key:=InputEventKey.new()
		key.physical_keycode=keycode
		key.pressed=down
		Input.parse_input_event(key)
		Input.flush_buffered_events()

func verify() -> void:
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	for i in range(24):await physics_frame
	# The production launcher skips UI construction under dummy display.
	# Call the real HUD constructor once to test its events and route totals;
	# this does not render a screenshot, nor change the operating scene.
	if DisplayServer.get_name()=="headless":
		island.call("_make_hud",island.get_node("Player"))
		await physics_frame
	var atlas:=island.find_child("IslandAtlas",true,false) as Control
	if atlas==null:
		push_error("IslandAtlas missing")
		quit(1)
		return
	var guide:=island.get_node("SchoolAscent")
	var player:=island.get_node("Player") as CharacterBody3D
	var camera:=root.get_camera_3d()
	var ok:bool=atlas!=null and not atlas.visible and player.is_on_floor() and camera==player.get_node("LookPivot/Camera3D") and absf(camera.fov-65.)<.001
	var point:Vector3=island.QUAY_STARTS.gateexit[0]
	ok=ok and player.position.distance_to(point)<.15
	var length_m:float=atlas.get("_school_m")
	var route:PackedVector3Array=guide.route
	var lower:Array=preload("res://assets/village/lower_lane.json").data.route
	var school:=island.get_node("Landmarks/B03_School") as Node3D
	var old:=0
	for row in route:
		var p:=school.to_local(row)
		if p.x> -6.0 and p.x<24.4 and p.z>27. and p.z<39.:old+=1
	for p in lower:
		if p[0]> -6.0 and p[0]<24.4 and p[2]>27. and p[2]<39.:old+=1
	ok=ok and absf(length_m-guide.remains[0])<.015 and roundi(length_m)==319 and old==0
	press(KEY_M)
	for i in range(4):await physics_frame
	ok=ok and atlas.visible
	var dst:=OS.get_environment("POOL_ATLAS_PROOF")
	if not dst.is_empty() and DisplayServer.get_name()!="headless":
		for i in range(3):await RenderingServer.frame_post_draw
		ok=ok and root.get_texture().get_image().save_png(dst)==OK
	press(KEY_M)
	for i in range(5):await physics_frame
	ok=ok and not atlas.visible and player.is_on_floor() and player.position.distance_to(point)<.15
	print("ATLAS_22 readout=",length_m," G=",guide.remains[0]," old spur=",old," M toggle and floor=",ok)
	quit(0 if ok else 1)

