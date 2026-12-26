extends "res://tests/verify_round_island_walk.gd"
## One initial probe at the public BeachRoad junction; after that, normal
## CharacterBody/keys the whole trip. Independent verify_p1_continuous_coast
## covers the approach from the unchanged port spawn and onward.

func _trip(label: String, legs: Array, run: bool=false) -> bool:
	var steps: Array[Vector3] = []
	for p in legs:
		steps.append(Vector3(p[0],0.0,p[1]))
	var ok := await _go(steps,run)
	ok = ok and not player.is_flying and player.is_on_floor() and _horizontal(player.global_position-steps[-1]).length() < .55
	_expect(ok, "%s %s" % [label,player.global_position])
	return ok

func _push(label: String, z:float, side:float) -> void:
	var before := player.global_position
	player.rotation.y=0 if side==-1 else PI
	_input_key(KEY_W,true)
	var closest:=INF
	for i in range(45):
		await physics_frame
		closest=minf(closest,(z-player.global_position.z)*side)
	_input_key(KEY_W,false)
	await _wait(10)
	var stop:=player.global_position
	_expect(closest>.16 and closest<.86 and before.distance_to(stop)>.18 and player.is_on_floor(), "blocked "+label+" at "+str(stop)+" clearance="+str(closest))

func _run() -> void:
	var scene:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(scene)
	await _wait(24)
	player=scene.get_node("Player")
	var shore:=scene.get_node_or_null("Landmarks/C034_ShoreEdge") as Node3D
	_expect(shore != null and not shore.find_children("*","StaticBody3D",true,false).is_empty(),"new beach rail and table colliders are present")
	_expect(not scene.get_node("IslandTerrain").find_child("BeachWalk",true,false).visible and scene.get_node("IslandTerrain").find_child("BeachRoad",true,false).visible,"no dirt veneer across road")
	if shore==null:
		quit(1)
		return
	for x in [-136.68,-151.32]:
		var tap:=shore.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x+1.05,2.93,-222.722),Vector3(x,2.93,-222.722)))
		_expect(not tap.is_empty() and shore.is_ancestor_of(tap.collider) and absf(tap.position.x-x-.438)<.035,"matching table edge at "+str(x))
	var surface:=shore.find_child("CastConcrete",true,false) as MeshInstance3D
	var vs:PackedVector3Array=surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var ix:PackedInt32Array=surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX]
	var lo:=INF
	var hi:=-INF
	var misses:=0
	var checks_on_ground:=0
	# Ignore the ground along the lateral ropes so that the guard cannot
	# substitute for a ground ray. Only the first 11 cm below the pavement.
	for k in range(0,ix.size(),3):
		var p:=surface.to_global((vs[ix[k]]+vs[ix[k+1]]+vs[ix[k+2]])/3.0)
		var hit:=shore.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.006,p-Vector3.UP*.11))
		if hit.is_empty() or not scene.get_node("IslandTerrain").is_ancestor_of(hit.collider):
			misses+=1
			continue
		var h:=p.y-float(hit.position.y)
		lo=minf(lo,h)
		hi=maxf(hi,h)
		checks_on_ground+=1
	_expect(checks_on_ground>500 and misses==0 and lo>.009 and hi<.046, "terrain-fitted pavement triangles %d, missed %d, lift %.4f to %.4fm" % [checks_on_ground,misses,lo,hi])
	var road:=_positions(preload("res://assets/village/terrain_contract.json").data.trails.BeachWalk)
	player.global_position=road[0]+Vector3.UP*.16
	player.velocity=Vector3.ZERO
	await _wait(24)
	_expect(await _go(road,false),"BeachRoad down onto the paved fork")
	await _trip("first bend", [[-115.3,-217.8],[-116.7,-220.3],[-119.9,-223.65]])
	await _push("from land on east run",-225.10,-1)
	await _trip("landward verge", [[-120.9,-223.58],[-124.15,-224.81],[-127.72,-226.05]])
	await _push("from land on west run",-227.56,-1)
	await _trip("through centre sand gate",[[-126.93,-225.76],[-123.93,-225.31],[-123.59,-226.40],[-123.14,-227.61],[-123.6,-229.05]])
	await _trip("seaward western run",[[-126.1,-229.35],[-127.61,-228.89]])
	await _push("from sea on west run",-227.56,1)
	await _trip("seaward eastern run",[[-125.45,-229.05],[-121.9,-228.51],[-119.86,-226.48]])
	await _push("from sea on east run",-225.09,1)
	await _trip("east exit onto C04",[[-118.0,-226.66],[-114,-226.35],[-111,-228],[-111,-232.5],[-111,-242.5]],true)
	await _trip("C04 back to the road fork",[[-111,-232],[-111,-228],[-112.65,-222.5],[-114.58,-218.77],[-115.4,-217.2]])
	await _trip("full path to the deck",[[-116.75,-220],[-120.4,-223.31],[-125.94,-225.39],[-131.13,-226.2],[-134.3,-226.85],[-139.36,-225.85],[-142.6,-225.41],[-144,-223.81],[-144,-221.68]],true)
	await _trip("back beside the ice shop",[[-144,-225.6],[-140,-226.1],[-137.71,-226.9],[-137.71,-231.8]])
	await _trip("unblocked beach frontage",[[-134.65,-231.12],[-134.65,-228.35],[-134.65,-226.72]])
	await _trip("west exit to inland gate",[[-130.0,-226.23],[-126.2,-225.37],[-121.74,-223.73],[-118.85,-222.08],[-116.48,-220.08],[-115.0,-215.0],[-115,-207.2]],true)
	_expect(longest_air<8 and max_frame_distance<.28,"continuous footing, no reset or warp")
	print("SHORE_EDGE ",passes,"/",checks," steps=",frames," distance=",travelled," max_step=",max_frame_distance," max_air=",longest_air)
	quit(0 if checks==passes else 1)
