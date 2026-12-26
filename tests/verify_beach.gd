extends "res://tests/verify_round_island_walk.gd"
## Start at the road junction once. Use only WASD/Shift to visit both points and return.
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var data: Dictionary = preload("res://assets/village/terrain_contract.json").data
	var road := _positions(data.trails.BeachWalk)
	player.global_position = road[0]+Vector3.UP*.16
	player.velocity = Vector3.ZERO
	await _wait(24)
	for site in ["C03_Seahouse","C04_Breakwater"]:
		var obj := island.get_node_or_null("Landmarks/"+site)
		_expect(obj != null and not obj.find_children("*","StaticBody3D",true,false).is_empty(),"solid "+site)
	var porch: Array[Vector3] = [Vector3(-119,1.4,-222),Vector3(-126,1.62,-225.9),
		Vector3(-139,2.18,-227.2),Vector3(-144,2.35,-225.01),Vector3(-144,2.35,-221.72)]
	var mole: Array[Vector3] = [Vector3(-126,1.62,-225.9),Vector3(-116,1.41,-227.1),
		Vector3(-111,1.45,-229),Vector3(-111,1.45,-231.1),Vector3(-111,1.49,-236),
		Vector3(-111,1.49,-242),Vector3(-111,1.49,-248),Vector3(-111,1.49,-252.34)]
	_expect(await _go(road,false),"BeachWalk to sand")
	_expect(await _go(porch,false),"reach shaved ice under the canopy")
	_expect(player.is_on_floor() and absf(player.position.y-2.35)<.08,"sand grade at the counter")
	porch.reverse()
	_expect(await _go([porch[1],porch[2]],false),"exit without crossing posts")
	_expect(await _go(mole,true),"run down the breakwater beyond the waterline")
	_expect(player.is_on_floor() and absf(player.position.y-1.49)<.08,"stable at sea end")
	player.rotation.y=0
	_input_key(KEY_W,true)
	await _wait(60)
	_input_key(KEY_W,false)
	await _wait(11)
	_expect(player.position.z>-253.20 and player.position.z<-252.4 and player.position.y>1.4,"end cable retains visitor")
	mole.reverse()
	_expect(await _go([mole[1],mole[2],mole[3],mole[4],mole[5],Vector3(-115,1.48,-224)],false),"return to shore")
	road.reverse()
	_expect(await _go(road,true),"regain beach road")
	_expect(longest_air<8 and max_frame_distance<.28,"continuous floor without open-sea reset")
	print("BEACH ",passes,"/",checks," meters=", travelled, " max_air=",longest_air, " max_step=",max_frame_distance)
	quit(0 if passes==checks else 1)
