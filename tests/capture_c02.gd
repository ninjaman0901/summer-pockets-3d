extends SceneTree
## Photograph the production launch scene; no camera or rendering changes in gameplay.

const VIEWS := [
    ["walk",Vector3(-247.02,7.94,-80.91),Vector3(-248.5,6.6,-101.00),64],
    ["east",Vector3(-231.2,8.30,-102.6),Vector3(-245.9,5.55,-112),62],
    ["reservoir",Vector3(-219, 44, -63),Vector3(-255, 6, -130),59],
    ["waterworks",Vector3(-252.7, 8.30, -100.4),Vector3(-261,7.35,-107.4),65],
    ["entry",Vector3(-247.03, 7.98, -88.3),Vector3(-246,7.5,-111),65],
    ["crest",Vector3(-259, 8.30, -102.3),Vector3(-238,7.4,-102.4),65],
    ["bank",Vector3(-259.4, 7.14, -118.1),Vector3(-242.5,6.38,-100.5),56],
    ["shelter",Vector3(-242.6,8.30,-102.1),Vector3(-236.9,7.83,-97.8),65],
    ["view",Vector3(-235.6,8.30,-102.1),Vector3(-264,5.9,-124),65],
    ["back",Vector3(-271.6, 12.65, -114.72),Vector3(-242.6,6.78,-102),42],
    ["west",Vector3(-309.8,6.7,-99),Vector3(-308.8,5.5,-113.4),65],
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
