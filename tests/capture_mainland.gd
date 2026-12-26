extends SceneTree
## P1 main island: fixed simulation, same driver and lens; no map, no HUD.
const VIEWS := [
  ["arrival",Vector3.ZERO,Vector3.ZERO],
  ["canopy",Vector3(27.42,3.650624,9.82),Vector3(48.855,3.650624,1.87)],
  ["turn",Vector3(40,3.650624,5),Vector3(48.855,3.650624,1.87)],
  ["landfall",Vector3(34,3.650624,5),Vector3(1,5,2)],
  ["deck",Vector3(48.80,3.650624,5),Vector3(48.80,3.025,-4.75)],
  ["stairs",Vector3(-1.4,7.8,5),Vector3(26,3,5)],
  ["school",Vector3(-264.7,5.85,55.3),Vector3(-258,7.72,40.8)],
  ["poolside",Vector3(-249.12,5.986,53.72),Vector3(-244,4.57,44.2)],
  ["clearing",Vector3(-148.95,7.01,22.1),Vector3(-149,6.0,40)],
  ["clearing_west",Vector3(-148.45,6.43,42.25),Vector3(-154,5.97,38)],
  ["lane_in",Vector3(-334,5.765,-13.9),Vector3(-364,5,-12)],
  ["lane_cross",Vector3(-346,5.751,-9.9),Vector3(-356.7,5.45,-19.2)],
  ["lane_gate",Vector3(-356,5.74,-12.88),Vector3(-351,5.35,-4.1)],
  ["lane_down",Vector3(-357,5.725,-10.46),Vector3(-375,5.62,-13.9)],
  ["lane_face",Vector3(-364,5.69,-15),Vector3(-371,5.22,-20.6)],
  ["lane_back",Vector3(-372.34,5.517,-9.76),Vector3(-340,5.27,-13.6)],
  ["lane_survey",Vector3(-357,39,-12.5),Vector3(-357,0,-12)],
  ["south_approach",Vector3(-116,4.41,-207.3),Vector3(-137,3.43,-218.7)],
  ["shore",Vector3(-109,4.37,-210),Vector3(-147,3.3,-217.6)],
  ["shore_return",Vector3(-130,4.28,-210.0),Vector3(-110,3.19,-216.2)],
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
