extends SceneTree
func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	var key := OS.get_cmdline_user_args()[0].trim_prefix("--harbor=")
	var start: Array = island.QUAY_STARTS[key]
	var player := island.get_node("Player") as CharacterBody3D
	for i in range(30):
		await physics_frame
	var camera := root.get_camera_3d()
	var aim := camera.global_position.direction_to(start[1])
	var ok := player.is_on_floor() and player.position.distance_to(start[0])<.15 and aim.dot(-camera.global_basis.z)>.995
	print("Harbor viewpoint ",key," ",player.position," result ",ok)
	quit(0 if ok else 1)
