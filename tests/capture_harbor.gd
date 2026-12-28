extends SceneTree
## Photograph the production launch scene; no camera or rendering changes in gameplay.

const VIEWS := [
 ["town",Vector3(41,3.65,-4),Vector3(-47,22,-10),33],
 ["hilltown",Vector3(37,3.65,4),Vector3(-45,23,-10),31],
 ["quayferry",Vector3(35,3.65,-12.5),Vector3(53,6.8,5),46],
 ["mole",Vector3(80,4.25,36.1),Vector3(102,3,32.1),56],
 ["beachwalk",Vector3(100,4.25,35.8),Vector3(76,3.4,32),53],
 ["baygate",Vector3(74,3.65,-6.2),Vector3(42.5,5.7,7),39],
 ["quaygate",Vector3(75,3.65,-4),Vector3(43,5.55,10),37],
 ["sidegate",Vector3(38,3.67,-10.6),Vector3(51,6.8,6),39],
 ["harborhill",Vector3(32,3.7,4.8),Vector3(-51,22,-9),32],
 ["coastal",Vector3(99,4.2,36.6),Vector3(74,3.2,31),49],
 ["terrace",Vector3(27,7,-9),Vector3(-36,16,-9),32],
 ["look",Vector3(74,4.2,-12),Vector3(-25,12,-14),24],
 ["look2",Vector3(39,3.7,-11),Vector3(-44,18,-12),28],
 ["look3",Vector3(24,5,8),Vector3(-33,15,-6),37],
 ["sky",Vector3(-7,60,-6),Vector3(-18,1,-7),70],
 ["gate",Vector3(42,3.67,-12.4),Vector3(51,6.5,5),57],
 ["fromferry",Vector3(50,11.6,3),Vector3(-42,15,-11),27],
 ["roofline",Vector3(37,5.1,0),Vector3(-45,19,-10),34],
 ["anime",Vector3(37,3.67,-13),Vector3(51,6.3,4.8),47],
 ["pier",Vector3(75.7,3.68,-6.7),Vector3(92,1.63,-6.7),48],
 ["eastwalk",Vector3(79,4.27,35.89),Vector3(103,3.1,31),45],
 ["frompark",Vector3(76,3.65,-7),Vector3(44,5,10.7),38],
 ["harborview",Vector3(72,3.65,-2.6),Vector3(33,5.85,7.9),43],
 ["hill",Vector3(60,9,-9),Vector3(-37,17,-8),35],
 ["floating",Vector3(77.45,3.68,-6.4),Vector3(88,1,-6.4),57],
 ["pierpath",Vector3(100,4.28,36.8),Vector3(77,3,31),64],
 ["arrival",Vector3(40,3.67,5),Vector3(-16,11,3),55],
 ["village",Vector3(41.2,4.5,5),Vector3(-39,17,-6),34],
 ["bow",Vector3(30,3.65,5),Vector3(56,6,5),56],
 ["berth",Vector3(88,38,28),Vector3(50,1,3),52],
 ["park",Vector3(73,3.65,-4.9),Vector3(40,4.1,5.3),52],
 ["watch",Vector3(72,3.66,-8),Vector3(39,4,12),42],
 ["boats",Vector3(77.3,3.65,-6.7),Vector3(91,1.7,-6.7),53],
 ["shore",Vector3(79,4.24,36.1),Vector3(104,2.2,30),60],
 ["seaview",Vector3(102,3,17),Vector3(79,3,35),58],
 ["coast",Vector3(-55,4.44,-209),Vector3(-112,3.8,-207),64],
 ["walk",Vector3(-57,5.7,70),Vector3(-145,5.5,70),60],
 ["steps",Vector3(27,3.67,5),Vector3(-9,9,5),61],
 ["side",Vector3(32,3.67,-11),Vector3(53,6.4,5),57],
 ["deck",Vector3(56,3.66,5),Vector3(19,5,5),62],
]
func _initialize() -> void:
	call_deferred("_capture")

func _capture() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Capture needs a rendered display, not headless.")
		quit(2)
		return
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not args[0].is_absolute_path():
		push_error("Supply an absolute output folder after --.")
		quit(2)
		return
	var output := args[0]
	if DirAccess.make_dir_recursive_absolute(output) != OK:
		push_error("Could not make capture folder.")
		quit(2)
		return
	var selected := []
	for id_idx in range(1, args.size()):
		selected.append(args[id_idx])
	var scene_path := String(ProjectSettings.get_setting("application/run/main_scene"))
	var scene := load(scene_path) as PackedScene
	if scene == null:
		quit(2)
		return
	var island := scene.instantiate() as Node3D
	root.add_child(island)
	var player := island.get_node_or_null("Player")
	if player != null:
		player.set_process_input(false)
		player.set_process_unhandled_input(false)
		player.set_physics_process(false)
	for child in island.get_children():
		if child is CanvasLayer:
			child.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var cam := Camera3D.new()
	cam.far = 2700.0
	cam.near = 0.08
	island.add_child(cam)
	cam.make_current()
	for i in range(8):
		await physics_frame
	var count := 0
	for shot in VIEWS:
		if not selected.is_empty() and not shot[0] in selected:
			continue
		cam.position = shot[1]
		cam.look_at(shot[2],Vector3.UP)
		cam.fov = shot[3]
		for frame in range(3):
			await RenderingServer.frame_post_draw
		var frame := root.get_texture().get_image()
		if frame == null or frame.is_empty() or frame.save_png(output.path_join(shot[0]+".png")) != OK:
			push_error("Could not save Godot frame " + shot[0])
			quit(3)
			return
		print("CAPTURE ", shot[0], " ", frame.get_size())
		count += 1
	quit(0 if count > 0 else 4)
