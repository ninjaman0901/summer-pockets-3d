extends SceneTree
## Real Godot camera captures. "arrival" is the player camera left untouched.
## Other views are surveyed tripods; verify_headland.gd and verify_beach.gd tests physical access separately.
const VIEWS := [
	["arrival",Vector3.ZERO,Vector3.ZERO],
	["headland",Vector3(109.2,4.25,51.6),Vector3(121.8,3.7,54.6)],
	["reservoir",Vector3(-234,8.30,-93.4),Vector3(-258,6.4,-106.8)],
	["beach",Vector3(-122.8,3.4,-224.1),Vector3(-144,3.15,-221.3)],
	["breakwater",Vector3(-111,3.14,-230.5),Vector3(-133,2.22,-233.6)],
	["porch",Vector3(-136.42,4.01,-230.05),Vector3(-145,4.95,-220.45)],
	["ice",Vector3(-143.36,4.01,-225.45),Vector3(-143.55,4.11,-220.30)],
	["sea",Vector3(-110.8,3.11,-234.53),Vector3(-111,2.45,-252.5)],
	["lookback",Vector3(-111.27,3.11,-251.39),Vector3(-136,4.07,-222)],
	["shoreline",Vector3(-95.27,11.3,-258.72),Vector3(-131,2.57,-229.37)],
	["fields",Vector3(-165.3,6.45,51.2),Vector3(-144,5.9,42)],
	["school",Vector3(-253,5.8,66.1),Vector3(-253,8.7,43)],
	["school_walk",Vector3(-240,5.9,40),Vector3(-254,5.6,34)],
]
func _initialize() -> void:
	_capture.call_deferred()

func _capture() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Capture needs real Godot graphics.")
		quit(2)
		return
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not args[0].is_absolute_path() or DirAccess.make_dir_recursive_absolute(args[0]) != OK:
		push_error("Supply writable absolute screenshot directory after --.")
		quit(2)
		return
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var island := scene.instantiate()
	root.add_child(island)
	var player := island.get_node("Player") as CharacterBody3D
	for i in range(18):
		await physics_frame
	player.set_process_input(false)
	player.set_process_unhandled_input(false)
	player.set_physics_process(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for item in island.get_children():
		if item is CanvasLayer:
			item.visible=false
	var cam := root.get_camera_3d()
	var count := 0
	for entry in VIEWS:
		if args.size()>1 and not entry[0] in args.slice(1):
			continue
		if entry[0] != "arrival":
			cam.global_position=entry[1]
			cam.look_at(entry[2],Vector3.UP)
		for i in range(2):
			await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		if frame == null or frame.is_empty() or frame.save_png(args[0].path_join(entry[0]+".png")) != OK:
			quit(3)
			return
		print("OFFROAD ",entry[0]," camera=",cam.global_position," FOV=",cam.fov, " pixels=",frame.get_size())
		count+=1
	quit(0 if count>0 else 4)
