extends "res://tests/verify_round_island_walk.gd"

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var streets = preload("res://assets/village/harbor.json").data
	for i in range(3):
		var path: Array[Vector3] = []
		for p in streets.lanes[i]:
			path.append(Vector3(p[0],p[2],p[1]))
		if i==0:
			path.append(JUNCTION)
		if i==1:
			path.reverse()
		if i==2:
			path.push_front(JUNCTION)
			path.push_front(Vector3(0,6.16,5))
		_expect(await _go(path,false), "continuous lane "+str(i))
	_expect(longest_air < 14,"ground contact")
	# Independent walks from the nearest point on a side street to each door.
	for lot in streets.lots:
		var center := Vector3(lot.p[0],lot.p[1],lot.p[2])
		var door := center + Basis(Vector3.UP,deg_to_rad(lot.yaw))*Vector3(-1.39,0,2.71)
		var start := Vector3.INF
		for lane in streets.lanes:
			for i in range(1,lane.size()):
				var a = lane[i-1]
				var b = lane[i]
				var p := Geometry3D.get_closest_point_to_segment(door,Vector3(a[0],a[2],a[1]),Vector3(b[0],b[2],b[1]))
				if door.distance_to(p)<door.distance_to(start):
					start=p
		player.global_position=start+Vector3.UP*.45
		player.velocity=Vector3.ZERO
		await _wait(30)
		var reached := await _go([door],false)
		_expect(reached and absf(player.position.y-door.y)<.42, "%s at %s" % [lot.id,player.position])
		_expect(await _go([start],false),"return to lane")
	print("Harbor street ",passes,"/",checks," unsupported ticks ",longest_air)
	quit(0 if passes==checks else 1)
