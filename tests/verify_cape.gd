extends "res://tests/verify_round_island_walk.gd"
func _run() -> void:
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(26)
	player=island.get_node("Player")
	var data=preload("res://assets/village/terrain_contract.json").data
	for k in ["ShrineSteps","ShrineDescent","LanternBeach"]:
		var span:=_positions(data.trails[k])
		player.position=span[0]+Vector3.UP*.17
		player.velocity=Vector3.ZERO
		await _wait(22)
		_expect(await _go(span,false) and player.is_on_floor(),k+" outward")
		span.reverse()
		_expect(await _go(span,false) and player.is_on_floor(),k+" return")
	var eye:=Vector3(-102.95,35.65,206.64)
	var space:=player.get_world_3d().direct_space_state
	for y in [6.,10.,15.]:
		var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(eye,Vector3(-69.32,y,323.53),1,[player.get_rid()]))
		_expect(not hit.is_empty() and "Lighthouse" in str(hit.collider.get_path()),"tower visible from entrance at y="+str(y))
	_expect(longest_air<13 and max_frame_distance<.23,"ground contact")
	print("CAPE ",passes,"/",checks," max air ",longest_air," distance ",travelled)
	quit(0 if checks==passes else 1)
