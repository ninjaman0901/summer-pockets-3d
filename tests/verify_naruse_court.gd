extends "res://tests/verify_round_island_walk.gd"
## Local physical approach. Full route coverage lives in the combined island test.

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(26)
	player = island.get_node("Player")
	var yard := island.get_node_or_null("Landmarks/NaruseCourt") as Node3D
	_expect(yard != null, "Naruse exterior loaded")
	if yard == null:
		quit(1)
		return
	var space := player.get_world_3d().direct_space_state
	_expect(yard.find_children("*","MeshInstance3D",true,false).size() == 8, "exterior, roof, glass and garden")
	for target in [[Vector3(2.0,1.45,1.6),Vector3(2,1.45,-.7)],
			[Vector3(-1.036,.77,5.31),Vector3(-1.036,.77,3.611)],
			[Vector3(-2.0,1.04,8.608),Vector3(-2.0,1.04,7.312)],
			[Vector3(6.412,1.469,6.361),Vector3(6.412,1.469,5.295)],
			[Vector3(6.0,1.04,6.0),Vector3(6.0,1.04,3.82)],
			[Vector3(-2.0,.13,9.0),Vector3(-2.0,.13,7.2)]]:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(yard.to_global(target[0]),yard.to_global(target[1]),1))
		_expect(not hit.is_empty() and yard.is_ancestor_of(hit.collider), "solid near " + str(target[1]))
	var safe := Vector3(-387.49,4.52,-43)
	player.global_position = safe
	player.velocity = Vector3.ZERO
	await _wait(30)
	for interior in [Vector3(-381.19,5.054,-43), Vector3(-384.26,5.025,-39.58),
			Vector3(-381.08,4.919,-48.1),Vector3(-384.26,4.205,-43), Vector3(-387.83,5.16,-39.31)]:
		player.call("request_flight_toggle")
		await _wait(2)
		player.global_position = interior
		player.call("request_flight_toggle")
		await _wait(16)
		_expect(player.is_on_floor() and player.global_position.distance_to(safe)<.12, "flight recovers outside sealed volume at " + str(interior))
	for dx in [0.,-.94,.94]:
		var road := Vector3(-399.1,3.62,-43+dx)
		player.global_position = road
		player.velocity = Vector3.ZERO
		await _wait(30)
		var path: Array[Vector3] = [Vector3(-395.3,3.3,-43+dx),Vector3(-390.4,4.52,-43+dx),Vector3(-388.3,4.52,-43+dx),Vector3(-384.39,4.52,-43+dx)]
		_expect(await _go(path,dx>0.0), "walk from WestRoad offset " + str(dx))
		_expect(player.is_on_floor() and absf(player.global_position.y-4.52)<.05, "reached stone court")
		if dx==0.0:
			var side: Array[Vector3] = [Vector3(-385.14,4.52,-43),Vector3(-385.31,4.52,-45),Vector3(-385.08,4.52,-49.91)]
			_expect(await _go(side,false), "cross garden to veranda")
			side.reverse()
			_expect(await _go(side,false),"return from veranda")
		path.reverse()
		path.append(road)
		_expect(await _go(path,dx<=0.0), "return along staircase offset " + str(dx))
		_expect(player.is_on_floor() and absf(player.global_position.y-3.25)<.11, "arrived at street")
	_expect(longest_air <= 1 and max_frame_distance<.17, "continuous stairs, no jumps")
	print("NARUSE COURT ",passes,"/",checks," travelled=",travelled," max_m=",max_frame_distance," unsupported=",longest_air)
	quit(0 if passes==checks else 1)
