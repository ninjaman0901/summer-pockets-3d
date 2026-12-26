extends "res://tests/verify_round_island_walk.gd"
## MarketStreet. No input or camera changes in game code.
## Real controller walks both directions; every front door has a passable path.
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var lots: Array = preload("res://assets/village/hamlets.json").data
	var entries := island.get_node("Landmarks")
	var road := _positions(preload("res://assets/village/terrain_contract.json").data.trails.MarketStreet)
	var count := 0
	var unique := {}
	var space := player.get_world_3d().direct_space_state
	for lot in entries.get_children():
		if not lot.has_node("MarketFacade"):
			continue
		count += 1
		var facade := lot.get_node("MarketFacade") as MeshInstance3D
		unique[facade.mesh.get_rid()] = true
		var index := -1
		for j in range(14,23):
			var p: Array = lots[j].p
			if lot.position.is_equal_approx(Vector3(p[0],p[1],p[2])):
				index = j
		_expect(index >= 14 and index <= 22 and facade.is_visible_in_tree(), "only selected MarketStreet homes, index=%d" % index)
		var goal: Vector3 = lot.to_global(Vector3(-1.39,0.0,2.71))
		var start := road[_nearest_index(road,goal)]
		player.global_position = start + Vector3.UP*.2
		player.velocity = Vector3.ZERO
		await _wait(16)
		var reached := await _go([goal],false)
		_expect(reached and absf(player.position.y-goal.y)<.24 and player.is_on_floor(), "door %d reached at %s" % [index,player.position])
		_expect(await _go([start],false), "return %d to lane" % index)
		for probe in [[-2.56,.95,2.74],[2.56,.95,2.74],[1.25,.41,2.89],[-1.39,1.15,1.91]]:
			var p: Vector3 = lot.to_global(Vector3(probe[0],probe[1],probe[2]))
			var a: Vector3 = lot.to_global(Vector3(probe[0],probe[1],3.20))
			var b: Vector3 = lot.to_global(Vector3(probe[0],probe[1],1.70))
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
			_expect(not hit.is_empty() and lot.is_ancestor_of(hit.collider) and hit.position.distance_to(p) < .09, "solid %d local x %s, z %s" % [index,probe[0],probe[2]])
	_expect(count == 9 and unique.size() == 9,"nine distinct exteriors, no other lots")
	var path := _stride(road, [])
	player.global_position = path[0] + Vector3.UP*.2
	player.velocity=Vector3.ZERO
	await _wait(18)
	_expect(await _go(path,false),"walk through the street")
	path.reverse()
	_expect(await _go(path,true),"run back without relocating")
	_expect(longest_air < 5 and max_frame_distance < .3,"continuous floor contact")
	print("MARKET STREET ",passes,"/",checks," travelled=",travelled," max jump=",max_frame_distance," unsupported=",longest_air)
	quit(0 if passes==checks else 1)

