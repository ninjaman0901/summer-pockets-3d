extends "res://tests/verify_round_island_walk.gd"

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var data: Dictionary = preload("res://assets/village/terrain_contract.json").data
	for key in data.trails:
		var path := _positions(data.trails[key])
		player.global_position = path[0]+Vector3.UP*.32
		player.velocity = Vector3.ZERO
		await _wait(24)
		_expect(await _go(path,false),key+" outbound")
		path.reverse()
		_expect(await _go(path,false),key+" return")
	_expect(longest_air<14,"ground contact")
	print("Trails ",passes,"/",checks," unsupported ticks ",longest_air)
	quit(0 if passes==checks else 1)
