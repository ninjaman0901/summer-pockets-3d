extends "res://tests/verify_round_island_walk.gd"
## Reset on the ring before each independent approach. Walk to each threshold.
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var ring := _positions(JSON.parse_string(FileAccess.get_file_as_string(TERRAIN_CONTRACT)).ring_centerline_xyz)
	for visit in [
		["B01_Office",0,2.7,0],
		["B02_Shop",-1,2.6,0],
		["B03_School",-10.8,4.2,0],
		["B04_Homes",-10.65,2.6,.48],
		["B04_Homes",-1.65,2.2,1.12],
		["B04_Homes",7.35,2.6,.64]
	]:
		var lot := island.get_node("Landmarks/"+visit[0]) as Node3D
		var goal := lot.to_global(Vector3(visit[1],visit[3],visit[2]))
		var road := ring
		if visit[0]=="B03_School":
			road = _positions(preload("res://assets/village/school_grade.json").data.climb).slice(-1)
		if visit[0]=="B04_Homes":
			road = _positions(preload("res://assets/village/terrain_contract.json").data.trails.VillageStreet)
		var start := road[_nearest_index(road,goal)]
		player.global_position = start + Vector3.UP*.2
		player.velocity = Vector3.ZERO
		await _wait(22)
		var reached:bool
		if visit[0]=="B03_School":
			reached=await _school_gate(lot) and await _go([lot.to_global(Vector3(-8.35,0.,18.4)),goal],false)
		else:
			reached=await _go([goal],false)
		_expect(reached and absf(player.position.y-goal.y)<.18, "%s door %s at %s" % [visit[0],visit[1],player.position])
		_expect(await _go([start],false), "return to road")
	print("Village approaches ",passes,"/",checks)
	quit(0 if passes==checks else 1)
