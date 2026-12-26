extends SceneTree
## Re-enter the production scene using the real launcher options. All proof
## frames come from the live eye, after the capsule has settled. No extra camera.
func _initialize() -> void:
	verify.call_deferred()

func verify() -> void:
	var args:=OS.get_cmdline_user_args()
	var key:=""
	var sky:="day"
	var output:=""
	for arg in args:
		if arg.begins_with("--harbor="):
			key=arg.trim_prefix("--harbor=")
		elif arg.begins_with("--time="):
			sky=arg.trim_prefix("--time=")
		elif arg.begins_with("--proof="):
			output=arg.trim_prefix("--proof=")
	var main:=load(String(ProjectSettings.get_setting("application/run/main_scene"))) as PackedScene
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	var island:=main.instantiate()
	root.add_child(island)
	var player:=island.get_node("Player") as CharacterBody3D
	var lens:=island.get_node("CapeView")
	var atmosphere:=island.get_node("CapeLight")
	if not island.QUAY_STARTS.has(key):
		push_error("Invalid start: "+key)
		quit(2)
		return
	var pose:Array=island.QUAY_STARTS[key]
	if not output.is_empty():
		if DisplayServer.get_name()=="headless" or not output.is_absolute_path() or output.get_extension()!="png":
			push_error("Rendered display and absolute output .png path required.")
			quit(2)
			return
		# Same clean image a visitor gets with H. Do not touch the lens,
		# projection, placement or active world in order to obtain a nicer shot.
		player.set_process_unhandled_input(false)
		player.set("_is_headless",true)
		if key!="attic":
			player.photo_mode_changed.emit(true)
			Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	for frame in range(24):
		await physics_frame
	var eye:=root.get_camera_3d()
	var expected:=2 if "--gallery" in args else (1 if "--lookout" in args else 0)
	if key=="marinaview":
		expected=9
	if key=="seawallview":
		expected=8
	if key=="campusview":
		expected=7
	if key=="seaboard":
		expected=6
	if key in ["water","pan","low"]:
		expected=3+["water","pan","low"].find(key)
	var ok:bool=lens.index==expected and atmosphere.PALETTES[atmosphere.time_of_day]==sky
	var vacant:bool="--vacant" in args
	ok=ok and island.has_node("Landmarks/A01_Port/BerthedFerry")!=vacant
	ok=ok and island.has_node("ClosedBoardingGate")==vacant
	var target: Vector3=pose[1]
	if expected:
		var photo:Array=lens.LENSES[expected]
		ok=ok and not player.is_physics_processing() and eye==lens.gallery and eye.global_position.distance_to(photo[0])<.01
		target=photo[1]
	else:
		ok=ok and player.is_on_floor() and eye==player.get_node("LookPivot/Camera3D")
		if pose.size()>2:
			ok=ok and absf(float(pose[2])-eye.fov)<.005
	ok=ok and eye.global_position.direction_to(target).dot(-eye.global_basis.z)>.999
	ok=ok and player.position.distance_to(pose[0])<.15
	if not output.is_empty() and ok and key=="attic":
		var climb:=island.get_node("SchoolAscent")
		var start:=player.position
		var button:=InputEventKey.new()
		button.physical_keycode=KEY_E
		button.pressed=true
		Input.parse_input_event(button)
		Input.flush_buffered_events()
		await physics_frame
		button=button.duplicate() as InputEventKey
		button.pressed=false
		Input.parse_input_event(button)
		Input.flush_buffered_events()
		for i in range(62):await physics_frame
		ok=climb.get("sash_open") and start.distance_to(player.position)<.05 and player.is_on_floor()
		print("LIVE WINDOW ",ok," feet=",player.position," camera=",eye.global_position)
		player.photo_mode_changed.emit(true)
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	if not output.is_empty() and ok:
		for i in range(4):
			await process_frame
			RenderingServer.force_draw(false,1./60.)
		var frame:=root.get_texture().get_image()
		ok=frame.get_size()==Vector2i(1280,720)
		ok=ok and DirAccess.make_dir_recursive_absolute(output.get_base_dir())==OK
		if ok:
			ok=frame.save_png(output)==OK
	if expected:
		if key=="marinaview":
			var escape:=InputEventKey.new()
			escape.physical_keycode=KEY_ESCAPE
			escape.pressed=true
			Input.parse_input_event(escape)
			Input.flush_buffered_events()
			await physics_frame
			escape=escape.duplicate() as InputEventKey
			escape.pressed=false
			Input.parse_input_event(escape)
			Input.flush_buffered_events()
			ok=ok and not lens.active and player.is_physics_processing()
		else:lens.set_view(0)
		for frame in range(32):
			await physics_frame
		ok=ok and player.is_on_floor() and player.position.distance_to(pose[0])<.15 and root.get_camera_3d()==player.get_node("LookPivot/Camera3D")
	print("CAPE_START ",key," ",sky," view=",expected," vacant=",vacant," feet=",player.position," FOV=",eye.fov," ok=",ok)
	quit(0 if ok else 1)
