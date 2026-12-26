extends SceneTree
## Photograph the production launch scene; no camera or rendering changes in gameplay.

const VIEWS := [
 ["above",Vector3(7,49,5.1),Vector3(7,1,5),64],
 ["island",Vector3(-311,660,2.9),Vector3(-311,0,3),60],
 ["approach",Vector3(41,27,27),Vector3(4,4,4),52],
 ["exit",Vector3(24,3.65,5),Vector3(1,5,5),67],
 ["top",Vector3(-2,8,5),Vector3(-15,7,5),65],
 ["along",Vector3(-8,8.2,5),Vector3(-9,8,21),68],
 ["stairs",Vector3(11,5.48,5),Vector3(-5,7,5),65],
 ["north",Vector3(28,3.65,1.35),Vector3(13,5,0.2),68],
 ["south",Vector3(20,3.7,9.1),Vector3(5,6,10.3),67],
 ["high",Vector3(-10.7,8.5,6),Vector3(-11,9,-5),66],
 ["road",Vector3(-320,5.85,16),Vector3(-320,5,56),68],
 ["quay",Vector3(32,3.65,5),Vector3(12,5,4),70],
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
