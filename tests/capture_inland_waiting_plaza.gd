extends SceneTree
## Prior close-up pavilion views follow the same rigid port transform in Port4.
const MAIN = preload("res://scripts/main_island.gd")

func _initialize() -> void:
	call_deferred("_capture")

func _capture() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Rendered frames need a display. The headless route tests are separate.")
		quit(2)
		return
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not args[0].is_absolute_path():
		push_error("Pass an absolute picture directory after --.")
		quit(2)
		return
	var output := args[0]
	if DirAccess.make_dir_recursive_absolute(output) != OK:
		push_error("Cannot create picture directory.")
		quit(2)
		return
	var packed := load(String(ProjectSettings.get_setting("application/run/main_scene"))) as PackedScene
	if packed == null:
		quit(2)
		return
	var island := packed.instantiate() as Node3D
	root.add_child(island)
	var player := island.get_node_or_null("Player") as Node3D
	if player != null:
		player.set_process_input(false)
		player.set_process_unhandled_input(false)
		player.set_physics_process(false)
	for child in island.get_children():
		if child is CanvasLayer:
			child.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var camera := Camera3D.new()
	camera.far = 1400.0
	camera.near = 0.07
	island.add_child(camera)
	camera.make_current()
	for i in range(6):
		await physics_frame
	var poses := [
		["01-harbor-and-inland-plaza", Vector3(12.56,7.98,97.88), Vector3(28.09,1.26,73.12), 67.80],
		["02-waiting-plaza-from-above", Vector3(23.2,9.8,73.8), Vector3(13.0,2.3,63.9), 60.0],
		["03-pavilion-stair-connection", Vector3(16.2,3.65,70.4), Vector3(14.0,3.2,62.4), 61.0]
	]
	if "--aerial-only" in args:
		poses.resize(1)
	for pose in poses:
		camera.position = MAIN.port3_to_port4(pose[1])
		camera.look_at(MAIN.port3_to_port4(pose[2]), Vector3.UP)
		camera.fov = pose[3]
		for frame in range(3):
			await RenderingServer.frame_post_draw
		var png := root.get_texture().get_image()
		if png == null or png.is_empty() or png.save_png(output.path_join(pose[0]+".png")) != OK:
			push_error("Could not write rendered frame: "+pose[0])
			quit(3)
			return
		print("CAPTURE ",pose[0]," ",png.get_size())
	quit()
