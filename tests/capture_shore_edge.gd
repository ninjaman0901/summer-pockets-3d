extends SceneTree
## Real Godot camera captures at fixed tripods. Physical access is
## independently tested in verify_shore_edge.gd and verify_beach.gd.
const VIEWS := [
	["south_approach",Vector3(-116,4.41,-207.3),Vector3(-137,3.43,-218.7)],
	["junction",Vector3(-109,4.37,-210),Vector3(-147,3.3,-217.6)],
	["shore_return",Vector3(-130,4.28,-210.0),Vector3(-110,3.19,-216.2)],
	["seating",Vector3(-138.2,3.98,-224.41),Vector3(-136.59,3.30,-222.48)],
	["bend",Vector3(-122.8,3.30,-224.1),Vector3(-142,3.55,-227.9)],
	["turn",Vector3(-116.7,2.74,-220.0),Vector3(-136,3.87,-230.4)],
	["shore",Vector3(-149.55,3.94,-226.46),Vector3(-122,2.90,-227.71)],
	["gate",Vector3(-137.89,2.64,-231.38),Vector3(-137.71,3.1,-223.10)],
	["approach",Vector3(-115,2.75,-214.88),Vector3(-119.47,2.50,-226.3)],
	["all",Vector3(-131.48,12.3,-249.38),Vector3(-132.9,2.08,-225.91)],
	["beach",Vector3(-122.8,3.4,-224.1),Vector3(-144,3.15,-221.3)],
	["breakwater",Vector3(-111,3.14,-230.5),Vector3(-133,2.22,-233.6)],
	["porch",Vector3(-136.42,4.01,-230.05),Vector3(-145,4.95,-220.45)],
	["ice",Vector3(-143.36,4.01,-225.45),Vector3(-143.55,4.11,-220.30)],
	["sea",Vector3(-110.8,3.11,-234.53),Vector3(-111,2.45,-252.5)],
	["lookback",Vector3(-111.27,3.11,-251.39),Vector3(-136,4.07,-222)],
	["shoreline",Vector3(-95.27,11.3,-258.72),Vector3(-131,2.57,-229.37)],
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
