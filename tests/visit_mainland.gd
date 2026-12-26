extends SceneTree
## Opt-in first-person starts, using the ordinary scene and player.
## The default project remains a walk from the original port.
const STARTS := {
	"bank": [Vector3(-235.8011,6.81066,-101.996),Vector3(-254,7.4,-110.5),-.0448],
	"valley": [Vector3(-106.1736,4.86724,38.3252),Vector3(-108,10,85),.0778],
	"office": [Vector3(-9.95056,4.26571,57.04603),Vector3(-45,8.5,86),.0603],
	"village": [Vector3(-155.2391,6.73757,85.23153),Vector3(-132,5.5,54),-.0700],
	"west": [Vector3(-339.04, 4.14, -12.75), Vector3(-363, 4.05, -11.86), -0.059],
	"shore": [Vector3(-122.8, 1.91, -224.10), Vector3(-142.0, 2.32, -224.06), -0.092],
	"court": [Vector3(-399.1,3.35,-43),Vector3(-386,4.42,-43),.039],
	"trail": [Vector3(-239.75,4.26,-204.97),Vector3(-244.4,4.21,-221.71),-.063],
	"bridge": [Vector3(-243.25,2.90,-304.0),Vector3(-242.12,2.12,-309.7),-.37],
	"mountain": [Vector3(-205.656,14.45,103.284),Vector3(-201.6628,16.2571,111.3411),0.05],
	"climb": [Vector3(-177.4526,21.2439,144.0578),Vector3(-163.5509,24.8722,144.7093),0.115],
	"ridge": [Vector3(-118.9354,46.0501,116.4246),Vector3(-103,50.25,118.3),0.17],
	"shelf": [Vector3(-253.02,2.48,-289.56),Vector3(-249,2.11,-296),-.08]
}

func _initialize() -> void:
	_begin.call_deferred()

func _begin() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not STARTS.has(args[0]):
		push_error("Use west, shore, court, trail, bridge, shelf, mountain, climb, ridge, office, valley, village or bank.")
		quit(2)
		return
	var visit: Array = STARTS[args[0]]
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var island := scene.instantiate()
	root.add_child(island)
	current_scene = island
	var player := island.get_node("Player") as CharacterBody3D
	var start: Vector3 = visit[0]
	var target: Vector3 = visit[1]
	var direction := (target - start) * Vector3(1,0,1)
	player.global_position = start
	player.velocity = Vector3.ZERO
	player.rotation.y = atan2(-direction.x,-direction.z)
	player.get_node("LookPivot").rotation.x = visit[2]
	player.reset_physics_interpolation()
	if DisplayServer.get_name() != "headless":
		# A normal visit returns control at once; no travel or time skip.
		if args.size() == 2 and args[1].is_absolute_path():
			for i in range(24):
				await physics_frame
			await RenderingServer.frame_post_draw
			print("VISIT ", args[0], " feet=",player.global_position," grounded=",player.is_on_floor())
			quit(0 if root.get_texture().get_image().save_png(args[1]) == OK else 3)
		return
	for i in range(35):
		await physics_frame
	var first := player.global_position
	var valid: bool = first.distance_to(start)<0.7 and player.is_on_floor() and not player.get("is_flying")
	Input.action_press("sp_forward")
	var airborne := 0
	for i in range(60):
		await physics_frame
		airborne += int(not player.is_on_floor())
	Input.action_release("sp_forward")
	for i in range(12):
		await physics_frame
	var advance := direction.normalized().dot(player.global_position-first)
	valid = valid and advance > 2.9 and advance < 3.5 and airborne == 0 and player.is_on_floor()
	print("VISIT ",args[0]," spawn=",first," forward_m=",advance," airborne=",airborne," ok=",valid)
	quit(0 if valid else 1)
