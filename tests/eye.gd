extends SceneTree
# QA only; create standard island and player. Place feet by physics, never fly.
# Every position settles on actual collision, aim uses ordinary pitch and yaw.
func _initialize() -> void:
	_capture.call_deferred()

func _key(keycode:Key):
	for down in [true,false]:
		var event := InputEventKey.new()
		event.physical_keycode=keycode
		event.keycode=keycode
		event.pressed=down
		Input.parse_input_event(event)
		Input.flush_buffered_events()

func _capture() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 1 or not args[0].is_absolute_path() or DirAccess.make_dir_recursive_absolute(args[0]) != OK:
		quit(2)
		return
	var settings: Dictionary = preload("res://tests/eyes.json").data
	for selected in args.slice(1):
		if not settings.has(selected):
			push_error("Unknown view: " + selected)
			quit(2)
			return
	var on_screen := DisplayServer.get_name()!="headless"
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var island := scene.instantiate()
	root.add_child(island)
	current_scene=island
	var player := island.get_node("Player") as CharacterBody3D
	var pivot := player.get_node("LookPivot") as Node3D
	var cam := player.get_node("LookPivot/Camera3D") as Camera3D
	for i in range(8):
		await physics_frame
	var atlas := island.find_child("IslandAtlas",true,false) as Control
	if on_screen:
		_key(KEY_H)
		print("PHOTO ",player.get("is_photo_mode"))
	var count := 0
	var failed := 0
	for key in settings:
		var entry: Array = settings[key]
		if not String(key).is_valid_identifier():
			push_error("Invalid camera label")
			quit(2)
			return
		if args.size()>1 and not key in args.slice(1):
			continue
		var want_map:bool = key.begins_with("map_")
		var pos:=Vector3(entry[0],entry[1],entry[2])
		var tgt:=Vector3(entry[3],entry[4],entry[5])
		var hit:Variant = player.call("_landing_feet",pos + Vector3.UP * 0.53,1.52)
		if hit == null:
			print("SKIP ",key,": no landing near ",pos)
			failed+=1
			continue
		player.global_position=hit
		player.velocity = Vector3.ZERO
		var dir:=tgt-player.global_position
		player.rotation.y=atan2(-dir.x,-dir.z)
		player.reset_physics_interpolation()
		for i in range(10):
			await physics_frame
		if not player.is_on_floor() or player.get("is_flying") or player.global_position.distance_to(hit)>0.32:
			print("SKIP ",key,": no support; feet=",player.global_position)
			failed+=1
			continue
		dir = (tgt - cam.global_position).normalized()
		pivot.rotation.x=asin(dir.y)
		if not on_screen:
			print("READY ",key, "  ",player.global_position, "  ",cam.global_position,"   ",player.get_floor_normal())
			count+=1
			continue
		if want_map:
			_key(KEY_M)
			if not atlas.visible:
				push_error("Map did not open.")
				quit(4)
				return
		for i in range(2):
			await process_frame
			RenderingServer.force_draw(false,1.0/60.0)
		if FileAccess.file_exists(args[0].path_join(key+".png")):
			push_error("Photo already exists; choose a new output directory.")
			quit(5)
			return
		var frame := root.get_texture().get_image()
		if frame == null or frame.is_empty() or frame.save_png(args[0].path_join(key+".png")) != OK:
			quit(3)
			return
		if want_map:
			_key(KEY_M)
			if atlas.visible:
				push_error("Map did not close.")
				quit(4)
				return
		print("CAP ",key," feet=",player.global_position," grounded=",player.is_on_floor()," camera=",cam.global_position," aim=",tgt," fov=",cam.fov," size=",frame.get_size())
		count+=1
	print("EYE VIEWS ",count," FAILED ",failed)
	quit(0 if count>0 and failed==0 else 1)
