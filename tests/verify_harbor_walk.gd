extends "res://tests/verify_round_island_walk.gd"
## Check both harbour states driving the actual player. -- --vacant removes the ship.
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var empty := "--vacant" in OS.get_cmdline_user_args()
	_expect(player.is_on_floor() and player.position.distance_to(DOCK)<.11, "default village-facing start")
	_expect(island.has_node("Landmarks/A01_Port/BerthedFerry") != empty, "docking state")
	if not empty:
		_expect(await _go([Vector3(44,2,5),Vector3(49,2,5),Vector3(59,2,5),DOCK],false),"straight across bow and back")
	_expect(await _go([Vector3(40,2,-2.1),Vector3(63,2,-2.1),Vector3(75,2,-2.68)],false),"lamp walk, low wall and gantry view")
	_expect(await _go([Vector3(76.8,2,-6.7),Vector3(78,2,-10.25),Vector3(82.86,2,-5.405),Vector3(83.30,2,-4.96)],false),"grate and wall opening to mooring ledge")
	_expect(await _go([Vector3(78,2,-10.25),Vector3(72,2,-12.55),Vector3(61,2,-12.7)],false),"lawn to gangway")
	_expect(await _go([Vector3(61,1.5,-16),Vector3(61,.78,-20.30)],false) and absf(player.position.y-.78)<.08,"descend onto float")
	_expect(await _go([Vector3(74,.78,-20.3),Vector3(100,.78,-21.1),Vector3(103.7,.78,-20.3)],false) and absf(player.position.y-.78)<.08,"walk to small craft and outer end")
	_expect(await _go([Vector3(61,.78,-20.3),Vector3(58.08,.78,-20.3),Vector3(61,.78,-20.3),Vector3(61,2,-12.6)],false) and absf(player.position.y-2)<.09,"under blue frame then up the ramp")
	_expect(await _go([Vector3(43,2,-12.6),Vector3(36.4,2,-12.04),Vector3(36.4,2,-4.93),Vector3(36.4,2,5),DOCK],false),"through open corridor under waiting roof")
	_expect(longest_air<8 and max_frame_distance<.22,"no teleport or fall")
	print("HARBOR WALK empty=", empty, " ", passes, "/", checks, " frames=",frames, " meters=", travelled, " airborne=",longest_air)
	quit(0 if checks==passes else 1)
