extends "res://tests/verify_round_island_walk.gd"

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var school := island.get_node("Landmarks/B03_School") as Node3D
	_expect(player.is_on_floor() and player.global_position.distance_to(DOCK)<.3,"normal launch at port")
	var contract: Dictionary = preload("res://assets/village/terrain_contract.json").data
	var ring := _positions(contract.ring_centerline_xyz)
	var hill:=_stride(_positions(preload("res://assets/village/school_grade.json").data.climb),[])
	var index:=_nearest_index(ring,hill[0])
	var path : Array[Vector3] = [Vector3(19.85,2,5),Vector3(-1.5,6.15,5)]
	path.append_array(_stride(_positions(contract.port_connector_xyz), []))
	var truncated : Array[Vector3] = []
	for i in range(index+1):
		truncated.append(ring[i])
	path.append_array(_stride(truncated, []))
	path.append_array(hill)
	_expect(await _go(path,true),"normal pier to stairs and ring and new slope to school")
	_expect(await _school_gate(school),"actual E gate opens after continuous walk")
	var gate: Array[Vector3] = []
	for p in [[-8.35,21.65],[-8.35,18.4],[-10.8, 18.0], [-10.8, 6.1], [2.9, 3.9], [-10.8, 8.65], [-12.92, 8.65], [-14.82, 8.65], [-15.1, 11.91], [-15.38, 12.34]]:
		gate.append(school.to_global(Vector3(p[0],0,p[1])))
	_expect(await _go(gate,false),"full school approach from roadside through gate and pool gate")
	var lap: Array[Vector3] = []
	for p in [[-15.38, 12.34], [-42.92, 12.34], [-42.92, 24.5], [-15.38, 24.5], [-15.38, 12.34]]:
		lap.append(school.to_global(Vector3(p[0],0,p[1])))
	_expect(await _go(lap,false),"walk one clockwise swimming pool loop")
	lap.reverse()
	_expect(await _go(lap,true),"run anticlockwise")
	var missed := 0
	var probes := 0
	for i in range(17):
		for j in range(51):
			for y in [.08,.15,.3,.5,1.35,2.65,3.02]:
				var origin := school.to_global(Vector3(-41.51+j*.49,y,13.27+i*.59625))
				var result: Variant = player.call("_landing_feet",origin,3.)
				if result != null:
					missed+=1
					if missed<4:
						print("UNEXPECTED WATER LANDING ",origin," -> ",result)
				probes+=1
	print("Wet grid violations ",missed,"/",probes)
	_expect(missed==0,"no surface or underwater F landing at seven heights")
	var dry_fail := 0
	var dry_count := 0
	for z in [12.34,24.5]:
		for j in range(53):
			var origin := school.to_global(Vector3(-42.27+j*.5,1.7,z))
			var result: Variant = player.call("_landing_feet",origin,3.)
			if result==null:
				dry_fail+=1
			dry_count+=1
	print("Dry-point unexpected rejections ",dry_fail,"/",dry_count)
	_expect(dry_fail==0,"dry deck landing clear throughout both long sides")
	var exit: Array[Vector3]=[]
	for p in [[-15.1, 11.91], [-14.81, 8.65], [-12.92, 8.65], [-10.8, 8.65], [-10.8,18.0],[-8.35,18.4],[-8.35,22.6]]:
		exit.append(school.to_global(Vector3(p[0],0,p[1])))
	_expect(await _go(exit,false),"exit both gates on foot")
	path.reverse()
	path.append(DOCK)
	_expect(await _go(path,true) and player.global_position.distance_to(DOCK)<.7,"continuous return down stair to pier")
	_expect(not player.get("is_flying") and longest_air<=15 and max_frame_distance<.23,"no teleport, fall, flight")
	print('B03_SPINE ',passes,'/',checks,' metres=',travelled,' frames=',frames,' max_air=',longest_air,' max_step=',max_frame_distance,' end=',player.global_position)
	quit(0 if passes==checks else 1)
