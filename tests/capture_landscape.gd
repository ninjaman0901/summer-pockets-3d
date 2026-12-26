extends SceneTree
## Photograph the production launch scene; no camera or rendering changes in gameplay.

const VIEWS := [
    ["farm_gate",Vector3(-148.95,7.01,22.1),Vector3(-149,6.0,40),65],
    ["farm_walk",Vector3(-149.2,6.425,34.5),Vector3(-147,6,41),62],
    ["farm_over",Vector3(-132,17,24),Vector3(-150,5.25,43),56],
    ["farm_close",Vector3(-148.45,6.43,42.25),Vector3(-154,5.97,38),65],
    ["aerial",Vector3(-307, 595, -840),Vector3(-307, 4, 6),40],
    ["top",Vector3(-311, 660, 2.9),Vector3(-311, 0, 3),60],
    ["bay",Vector3(85, 21, -6),Vector3(-15, 6, 18),50],
    ["reservoir",Vector3(-219, 44, -63),Vector3(-255, 6, -130),59],
    ["beach",Vector3(-115, 3, -215),Vector3(-163, 2, -223),63],
    ["west",Vector3(-320, 5.85, 16),Vector3(-320, 5, 56),68],
    ["ridge",Vector3(-190, 148, 232),Vector3(-224, 5, 25),61],
    ["walk",Vector3(-241, 8.1, -85),Vector3(-262, 5, -119),63],
    ["highway",Vector3(-56, 5.68, 71),Vector3(-164, 5, 70),68],
    ["junction",Vector3(-22, 6, 58),Vector3(-26, 5, 77),66],
    ["light",Vector3(-51, 24, 303),Vector3(-66, 22, 322),54],
    ["headland",Vector3(61, 137, 209),Vector3(-42, 5, 203),68],
    ["portroad",Vector3(59, 4.6, 43),Vector3(32, 3.8, 38),68],
    ["schoolroad",Vector3(-202, 11, 75),Vector3(-247, 5, 64),65],
    ["approach",Vector3(-99, 10, 281),Vector3(-76, 17, 307),65],
    ["village",Vector3(-311, 18, 47),Vector3(-337, 5, 35),62],
    ["seaside",Vector3(-93, 4.48, -209),Vector3(-151, 3.8, -207),62],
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
