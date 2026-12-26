extends "res://tests/verify_round_island_walk.gd"
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	_expect(player.global_position.distance_to(DOCK)<.09, "start facing village on landing")
	_expect(await _go([Vector3(44,2,5),Vector3(48,2,5),Vector3(59,2,5)],false), "through gate to open bow deck")
	_expect(await _go([Vector3(46,2,5),DOCK],false),"walk ashore")
	_expect(await _go([Vector3(40,2,-2),Vector3(71,2,-2),Vector3(76.8,2,-6.7)],false),"grass and fishing pier")
	_expect(await _go([Vector3(71,2,-6.7),Vector3(40,2,-6.7),DOCK],false),"return from shore")
	_expect(await _go([Vector3(40,2,13.3),Vector3(44,2,13.3),Vector3(40,2,13.3),DOCK],false),"opposite quay")
	_expect(await _go([Vector3(20,2,5),Vector3(-2,6.15,5),JUNCTION],false),"exit to town")
	_expect(longest_air<12 and max_frame_distance<.22,"continuous contact")
	var space: PhysicsDirectSpaceState3D = island.get_world_3d().direct_space_state
	for x in [48.,56.,65.]:
		for z in [-3.,5.,11.]:
			var hit:Dictionary=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,3.6,z),Vector3(x,1,z)))
			_expect(not hit.is_empty() and absf(hit.position.y-2)<.12, "quay/deck at %s %s"%[x,z])
	print("Berth ",passes,"/",checks," unsupported ",longest_air)
	quit(0 if passes==checks else 1)
