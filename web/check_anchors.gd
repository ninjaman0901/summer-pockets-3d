extends SceneTree
## Test every atlas destination with the same water and capsule check as the web bridge.
## Run with godot --headless --path . --fixed-fps 60 --script web/check_anchors.gd
func _initialize() -> void:
	check.call_deferred()
func check() -> void:
	var world := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(world)
	for _tick in range(10):
		await physics_frame
	var player := world.get_node("Player") as CharacterBody3D
	var n := 0
	var anchors := preload("res://scripts/kamome_web.gd").TRAVEL
	for key in anchors:
		var spot: Vector3 = world.QUAY_STARTS[key][0]
		var landing: Variant = player._landing_feet(spot + Vector3.UP * .12, .74)
		if landing == null:
			print("FAIL ", key, ": no full-capsule contact")
			continue
		player.global_position = landing
		player.velocity = Vector3.ZERO
		for _tick in range(12):
			await physics_frame
		var passed := player.is_on_floor() and player.global_position.distance_to(spot) < .16
		print("PASS " if passed else "FAIL ", key, "  feet=", player.global_position)
		if passed:
			n += 1
	print("ANCHORS ", n, "/", anchors.size())
	quit(0 if n == anchors.size() else 1)
