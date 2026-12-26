extends SceneTree
## Verifies real player movement in the optional V overview. No camera injection.
const DATA := preload("res://assets/village/terrain_contract.json")
const PAN := preload("res://scripts/island_overview.gd")
var checked := 0
var failed := 0
var on_screen := DisplayServer.get_name() != "headless"
var output := ""

func _initialize() -> void:
	_run.call_deferred()

func _ticks(n: int) -> void:
	for i in n:
		await physics_frame

func _check(ok: bool, description: String) -> void:
	checked += 1
	if not ok:
		print("FAIL ", description)
		failed += 1
	else:
		print("PASS ", description)

func _key(code: Key) -> void:
	for down in [true,false]:
		var event := InputEventKey.new()
		event.physical_keycode = code
		event.keycode = code
		event.pressed = down
		Input.parse_input_event(event)
		Input.flush_buffered_events()

func _shot(label: String) -> void:
	if not on_screen or output.is_empty():
		return
	var name := output.path_join(label+".png")
	if FileAccess.file_exists(name):
		push_error("Refusing to overwrite an existing photo.")
		quit(5)
		return
	await process_frame
	RenderingServer.force_draw(false,1./60.)
	var img := root.get_texture().get_image()
	_check(img != null and not img.is_empty() and img.save_png(name)==OK,label+" Godot photo saved")

func _inside(camera: Camera3D) -> void:
	var size := root.get_visible_rect().size
	var count := 0
	var nearest := 1.0
	for coord in DATA.data.shore_curve_xz_y_near_minus_0p82:
		var world := Vector3(coord[0],0.,coord[1])
		var screen := camera.unproject_position(world) / size
		nearest = minf(nearest,minf(minf(screen.x,1.-screen.x),minf(screen.y,1.-screen.y)))
		if not camera.is_position_behind(world) and screen.x >= 0. and screen.x<=1. and screen.y>=0. and screen.y <=1.:
			count += 1
	_check(count>2000 and count==DATA.data.shore_curve_xz_y_near_minus_0p82.size() and nearest>.015, "full shoreline sample count=%d viewport=%s min margin=%.3f" % [count,size,nearest])

func _run() -> void:
	if on_screen:
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--shots="):
				output = arg.trim_prefix("--shots=")
				if not output.is_absolute_path() or DirAccess.make_dir_recursive_absolute(output)!=OK:
					quit(3)
					return
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var world := scene.instantiate()
	root.add_child(world)
	current_scene = world
	var player := world.get_node("Player") as CharacterBody3D
	var pivot := player.get_node("LookPivot") as Node3D
	var cam := pivot.get_node("Camera3D") as Camera3D
	var sky := world.get_node("SummerDaylight/PaintedSkyAndAir") as WorldEnvironment
	var ring := world.get_node("IslandTerrain/IslandRingRoad") as MeshInstance3D
	var home := Vector3(40.,2.02,5.)
	var direct := "--whole-island" in OS.get_cmdline_user_args()
	await _ticks(18)
	if not direct:
		_check(player.is_on_floor() and not player.get("is_flying") and player.global_position.distance_to(home)<.11,"ordinary port spawn")
		_key(KEY_V)
		await _ticks(6)
	_check(player.get("is_flying") and cam.current and absf(cam.fov-PAN.VIEW_FOV)<.02 and cam.position.is_zero_approx(), "survey uses ordinary F camera")
	_check(player.global_position.y>350 and ring.lod_bias>2000. and sky.environment.fog_depth_end>3000.,"aerial focus")
	_inside(cam)
	if on_screen:
		_key(KEY_H)
		await _ticks(2)
		_check(player.get("is_photo_mode"),"H hides instructions")
		await _shot("island")
		_key(KEY_M)
		await _ticks(3)
		var atlas := world.find_child("IslandAtlas",true,false) as Control
		await process_frame
		_check(atlas.visible and not atlas.get("pin").visible,"M off-map pin hidden")
		_key(KEY_M)
		await _ticks(2)
		_check(not atlas.visible,"M closes")
	var anchor := player.global_position
	Input.action_press(&"sp_run")
	Input.action_press(&"sp_forward")
	await _ticks(30)
	Input.action_release(&"sp_forward")
	Input.action_release(&"sp_run")
	await _ticks(4)
	_check(player.global_position.distance_to(anchor)>45. and player.global_position.y<anchor.y-22., "W + Shift moves high view")
	_key(KEY_V)
	await _ticks(5)
	_check(player.global_position.distance_to(anchor)<.01,"V reframes whole island")
	if on_screen:
		_key(KEY_F)
	else:
		player.call("request_flight_toggle")
	await _ticks(26)
	_check(not player.get("is_flying") and player.is_on_floor() and player.global_position.distance_to(home)<.11,"F returns to dry quay")
	_check(is_equal_approx(cam.near,.07) and is_equal_approx(cam.far,2000.) and is_equal_approx(cam.fov,65.) and is_zero_approx(pivot.rotation.x) and absf(player.rotation.y-PI*.5)<.001, "original view direction and lens restored")
	_check(is_equal_approx(ring.lod_bias,256.) and is_equal_approx(sky.environment.fog_depth_end,720.) and is_equal_approx(player.get("fly_speed"),8.),"restored visibility and flight speed")
	if on_screen:
		await _shot("quay")
		_key(KEY_M)
		await _ticks(4)
		await process_frame
		_check(world.find_child("IslandAtlas",true,false).get("pin").visible,"M position pin restored")
		_key(KEY_M)
		_key(KEY_H)
	Input.action_press(&"sp_forward")
	await _ticks(60)
	Input.action_release(&"sp_forward")
	await _ticks(12)
	_check(player.global_position.x<home.x-2.9 and player.is_on_floor(),"ordinary walking resumes")
	var back := player.global_position
	player.rotation.y = .726
	pivot.rotation.x = -.123
	_key(KEY_V)
	await _ticks(4)
	_check(player.get("is_flying") and player.global_position.distance_to(anchor)<.02,"V from second ground position")
	if on_screen:
		_key(KEY_F)
	else:
		player.call("request_flight_toggle")
	await _ticks(20)
	_check(player.is_on_floor() and player.global_position.distance_to(back)<.11 and absf(player.rotation.y-.726)<.001 and absf(pivot.rotation.x+.123)<.001,"second round preserves position and gaze")
	print("ISLAND_OVERVIEW ", checked-failed,"/",checked," ok=",failed==0)
	quit(0 if failed==0 else 1)
