extends "res://tests/verify_round_island_walk.gd"
## This is an independent approach from a nearby road, not a full-island run.
## Uses the regular player, controls and imported school geometry. All tests after
## the single starting placement are continuous movement, including F above water.

var school: Node3D


func _p(x: float, z: float, h: float = 0.136) -> Vector3:
	return school.to_global(Vector3(x,h,z))


func _path(local: Array, fast: bool, label: String) -> void:
	var world: Array[Vector3] = []
	for pair in local:
		world.append(_p(pair[0], pair[1]))
	var reached := await _go(world,fast)
	print("After ",label," ", school.to_local(player.global_position))
	_expect(reached and player.is_on_floor(),label)


func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	school = island.get_node("Landmarks/B03_School")
	var water := school.find_child("PoolWater", true, false) as MeshInstance3D
	_expect(water != null and water.material_override is ShaderMaterial,"school water only: shader in use")
	if water:
		var bounds := water.get_aabb()
		_expect(absf(bounds.size.x-24.86)<.01 and absf(bounds.size.z-9.95)<.01,"25 m basin with inset water")
	var trees:=school.find_child("B03Green",true,false) as MeshInstance3D
	_expect(trees!=null and trees.material_override is ShaderMaterial and trees.material_override.shader==preload("res://lighting/lane_foliage.gdshader"),"foliage separate from masonry")
	# This check covers the whole island. Allow only the two original pool
	# hazards, the lookout sill & physical attic desk, closed house interior, and the two shelf rock/roof hulls.
	# A relocated, missing or extra tag anywhere else must fail the test.
	var expected: Array[String] = [
		"Landmarks/B03_School/SchoolPoolNoLanding",
		"Landmarks/B03_School/LadderRail",
		"Landmarks/B03_School/OutlookSill",
		"Landmarks/B03_School/AtticDesk/DeskBody",
		"Landmarks/NaruseCourt/ExteriorOnly",
		"Landmarks/OuterShelf/CapeRock",
		"Landmarks/OuterShelf/ShelterWall",
	]
	var tagged: Array[String] = []
	for body in island.find_children("*", "StaticBody3D", true, false):
		if body.get_meta(&"no_landing",false):
			print("No landing: ",body.get_path())
			tagged.append(String(island.get_path_to(body)))
	tagged.sort()
	expected.sort()
	_expect(tagged==expected, "no extra restriction on reservoir, coast, village or new sites")
	_expect(tagged.has("Landmarks/B03_School/SchoolPoolNoLanding") and tagged.has("Landmarks/B03_School/LadderRail"), "no F landing on water or overhanging handrails")
	# Retain this exact XZ sample. The older flat-school fixture placed
	# this avatar >2 m above today's *lower* lane, recording a false fall.
	var space:=player.get_world_3d().direct_space_state
	var cast:=PhysicsRayQueryParameters3D.create(_p(-10.8,28.6,.2),_p(-10.8,28.6,-6.),1,[player.get_rid()])
	var contact:=space.intersect_ray(cast)
	var road:bool=not contact.is_empty() and "/CampusEntryGround/GateRoad/" in String(contact.collider.get_path())
	_expect(road,"graded GateRoad below same pool-lap XZ")
	if not road:
		quit(1)
		return
	var origin:Vector3=contact.position
	print("APRON_ACTIVE_GRADE ",school.to_local(origin))
	_expect(absf(school.to_local(origin).y+1.9)<.21,"known height of approved slope at this approach")
	player.global_position = origin + Vector3.UP*.25
	player.velocity = Vector3.ZERO
	await _wait(28)
	_expect(player.is_on_floor(), "start on last span of school lane")
	_expect(await _school_gate(school),"open the outer school gate before pool lap")
	await _path([[-8.35,21.65],[-8.35,18.4],[-10.8, 18.0], [-10.8, 6.1], [2.9, 3.9], [-10.8, 8.65], [-12.92, 8.65], [-14.82, 8.65], [-15.1, 11.91], [-15.38, 12.34]],false,"school gate, court, ramp and pool gate")
	await _path([[-18.64,12.2]],false,"turn toward water")
	_expect(absf(school.to_local(player.global_position).y-.16)<.045,"stand on dry raised apron")
	# Walk forward at the water. The rim mesh stops the capsule above dry tiles.
	player.rotation.y = 0.0
	_input_key(KEY_W,true)
	await _wait(64)
	_input_key(KEY_W,false)
	await _wait(9)
	var p := school.to_local(player.global_position)
	_expect(p.z > 12.44 and p.z < 12.9 and player.is_on_floor(),"edge reliably stops walking at water")
	var restart := player.global_position
	player.call("request_flight_toggle")
	await _wait(4)
	_input_key(KEY_SPACE,true)
	await _wait(11)
	_input_key(KEY_SPACE,false)
	_input_key(KEY_W,true)
	await _wait(44)
	_input_key(KEY_W,false)
	await _wait(4)
	p=school.to_local(player.global_position)
	print("Above swimming pool ",p)
	_expect(p.z>13.8 and p.z<22.4 and p.y>1.1 and p.y<2.4 and player.get("is_flying"),"fly over water within ordinary drop range")
	player.call("request_flight_toggle")
	await _wait(24)
	_expect(player.global_position.distance_to(restart)<.12 and player.is_on_floor() and not player.get("is_flying"),"F restores previous dry deck rather than standing on water")
	await _path([[-15.38, 12.34], [-42.92, 12.34], [-42.92, 24.5], [-15.38, 24.5], [-15.38, 12.34]],false,"both sides and both ends")
	await _path([[-15.38, 12.34], [-15.38, 24.5], [-42.92, 24.5], [-42.92, 12.34], [-15.38, 12.34]],true,"reverse at running speed")
	await _path([[-15.1, 11.91], [-14.81, 8.65], [-12.92, 8.65], [-10.8, 8.65], [-10.8,18.0],[-8.35,18.4],[-8.35,22.6]],false,"walk out both gates")
	_expect(await _go([origin],false),"return to road")
	_expect(longest_air < 12,"physical ground contact")
	print("B03_POOL ",passes,"/",checks," walking metres ",travelled," maximum airborne ticks ",longest_air)
	quit(0 if passes == checks else 1)

