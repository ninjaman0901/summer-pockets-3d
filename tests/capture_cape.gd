extends SceneTree
## Secondary inspection cameras. For exact production launch shots instead
## run: bash run-cape.sh 1 --proof /absolute/path.png (repeat for 2–8).

const VIEWS := [
 ["portfish",Vector3(60.9,3.65,-12.7),Vector3(87,1.65,-21.5),41],
 ["slip",Vector3(102,2.43,-20.7),Vector3(58,2.2,-31),23],
 ["inlet",Vector3(67.8,3.65,-3.42),Vector3(105,3.9,1.7),24],
 ["return",Vector3(73,3.65,-2.7),Vector3(32,5.6,.33),28],
 ["across",Vector3(78,3.65,-10.25),Vector3(109,3.5,15),46],
 ["rightbank",Vector3(69.8,3.65,-11.2),Vector3(63,3.74,13),62],
 ["wide",Vector3(113,41,-43),Vector3(52,2,2),53],
 ["quay",Vector3(40,3.65,5),Vector3(8,7.9,5),64],
 ["upper",Vector3(-102.9,35.65,206.9),Vector3(-69.32,11,323.53),44],
 ["torii",Vector3(-102.99,35.65,206.49),Vector3(-69.32,15,323.53),45],
 ["sight",Vector3(-102.94,35.65,206.71),Vector3(-69.32,31.,323.53),50.5],
 ["court",Vector3(-101,35.65,213.4),Vector3(-105,36.6,199),60],
 ["wall",Vector3(-53.81,5.75,211.4),Vector3(-50.2,5.64,225),56],
 ["bend",Vector3(-51.91,5.82,215.15),Vector3(-46,5.5,226),60],
 ["approach",Vector3(-51.88,4.91,303.44),Vector3(-58.39136,6.23,322.3504),74.],
 ["tower",Vector3(-51.5,5.07,308),Vector3(-68,9.6,323.5),55],
 ["gallery",Vector3(-68.5,17.03,321.69),Vector3(-51.5,4.1,298),48],
 ["sun",Vector3(-87.,19.8,328.),Vector3(-71.4,16.7,320.33),48.5],
 ["bay",Vector3(-20,31,294),Vector3(-63,5,304),54],
 ["climb",Vector3(-113,28.5,183.8),Vector3(-121,32,192),55]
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
		if not args[id_idx].begins_with("--"):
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
	var leg := island.get_node("CapeLight")
	var base_light:int = leg.time_of_day
	for shot in VIEWS:
		if not selected.is_empty() and not shot[0] in selected:
			continue
		leg.set_time(1 if shot[0]=="sun" else (2 if shot[0]=="wall" else base_light))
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
