extends "res://tests/verify_round_island_walk.gd"

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	_expect(island.get_node_or_null("Landmarks/A01_Port/BerthedFerry")==null,"ferry assembly removed")
	_expect(island.has_node("ClosedBoardingGate"),"safety gate deployed")
	player.rotation.y=-PI/2
	_input_key(KEY_W,true)
	await _wait(145)
	_input_key(KEY_W,false)
	await _wait(12)
	_expect(player.position.x>43 and player.position.x<43.7 and player.is_on_floor(),"stop before water")
	var result:=player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(56,15,5),Vector3(56,0,5)))
	_expect(result.is_empty(),"berth is clear")
	_expect(await _go([DOCK,Vector3(40,2,-6),Vector3(72,2,-6)],false),"reach lookout")
	print("Departure ",passes,"/",checks)
	quit(0 if checks==passes else 1)
