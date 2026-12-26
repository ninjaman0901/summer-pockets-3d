extends SceneTree
## Photograph the production launch scene; no camera or rendering changes in gameplay.

const VIEWS := [
	["01-sheltered-bay", Vector3(94,47,44), Vector3(25,3,-1), 59.0],
	["02-road-around-island", Vector3(-26,197,111), Vector3(-37,4,-8), 58.5],
	["03-ring-arrival-junction", Vector3(1.95,9.55,5.4), Vector3(-8.8,6.6,7.05), 68.0],
	["04-lighthouse-fork-south", Vector3(11.7,13.4,-32.3), Vector3(13.05,13.5,-44.15), 65.0],
	["05-lighthouse-fork-north", Vector3(9.8,14.35,-49.1), Vector3(12.9,12.85,-39.7), 67.0],
	["06-west-loop", Vector3(-93.0,15.1,16.0), Vector3(-97.4,15.1,-13.0), 65.0],
	["07-lighthouse-spur", Vector3(21.25,16.7,-44.8), Vector3(29.0,22.2,-54), 65.0],
	["08-open-bay-from-pier", Vector3(51.4,3.65,7.0), Vector3(27.8,3.9,-7.5), 71.0],
	["09-boot-view", Vector3(40.0,3.67,5), Vector3(20,3.67,5), 65.0],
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
