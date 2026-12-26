extends "res://tests/verify_round_island_walk.gd"

var air_frames:=0
func _physics_process(_dt:float) -> bool:
	if player!=null:
		if not player.is_on_floor():
			air_frames+=1
		else:
			if air_frames>5: print("Air until ",player.position," ticks ",air_frames)
			air_frames=0
	return false
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var data: Dictionary = preload("res://assets/village/terrain_contract.json").data
	var ring := _positions(data.ring_centerline_xyz)
	var harbor := _positions(data.trails.HarborRoad)
	var route: Array[Vector3] = [DOCK,Vector3(19.85,2,5),Vector3(-1.5,6.15,5)]
	route.append_array(_stride(_positions(data.port_connector_xyz),[]))
	route.append_array(_stride(ring.slice(0,_nearest_index(ring,harbor[0])+1),[]))
	route.append_array(_stride(harbor.slice(0,_nearest_index(harbor,Vector3(85.5,2.7,47))+1),[]))
	_expect(await _go(route,true),"walk from ferry to harbor bend")
	var coast: Array[Vector3] = [Vector3(85.5,2.6,37),Vector3(85.5,2.6,35),Vector3(85.5,1.24,30),Vector3(93,1.24,27)]
	_expect(await _go(coast,false) and absf(player.position.y-1.24)<.2,"descend to sand")
	coast.reverse()
	_expect(await _go(coast,false) and absf(player.position.y-2.6)<.2,"ascend to rope walk")
	route.reverse()
	_expect(await _go(route,true),"return to ship")
	_expect(longest_air<14 and max_frame_distance<.25,"walk without falling")
	print("Quay ",passes,"/",checks," max air ",longest_air," length ",travelled)
	quit(0 if checks==passes else 1)
