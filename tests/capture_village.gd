extends SceneTree
## Photograph the production launch scene; no camera or rendering changes in gameplay.

const VIEWS := [
    ["office",Vector3(-43, 7, 68),Vector3(-40, 7.5, 81),56],
    ["shop",Vector3(-10, 6.1, 46),Vector3(-20, 6.6, 49),54],
    ["school",Vector3(-264.7,5.85,55.3),Vector3(-258,7.72,40.8),57],
    ["pool",Vector3(-236,15.5,60),Vector3(-245.5,4.32,39),56],
    ["poolside",Vector3(-249.12,5.986,53.72),Vector3(-244,4.57,44.2),65],
    ["entrance",Vector3(-259.39,5.85,66.8),Vector3(-258.20,6.44,45),55],
    ["homes",Vector3(-343, 6.5, 43),Vector3(-352, 6.5, 55),55],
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
	cam.far = 1400.0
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
