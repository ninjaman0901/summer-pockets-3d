extends "res://tests/verify_round_island_walk.gd"
## Normal spawn, actual keyboard input, no warp to the turnout.

func _run() -> void:
	var island := (load(String(ProjectSettings.get_setting("application/run/main_scene"))) as PackedScene).instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var data: Dictionary = preload("res://assets/village/terrain_contract.json").data
	var cape := island.get_node_or_null("Landmarks/C01_Headland") as Node3D
	_expect(cape != null and (cape.global_position - Vector3(118,2.6,53)).length()<.02, "The production scene instantiates C01 at the authored pad.")
	if not cape:
		_result()
		return
	_expect(cape.find_children("*","StaticBody3D",true,false).size()>0, "Cape solids imported as collisions.")
	_expect(cape.find_children("*","MeshInstance3D",true,false).size()>=8, "Pine, shoreline, meadow and furniture are visible mesh batches.")
	var route: Array[Vector3] = [DOCK, Vector3(19.85, 2, 5), Vector3(-1.5, 6.15, 5.0)]
	route.append_array(_stride(_positions(data.port_connector_xyz),[]))
	var ring := _positions(data.ring_centerline_xyz)
	var harbor := _positions(data.trails.HarborRoad)
	var j := _nearest_index(ring,harbor[0])
	var k := _nearest_index(harbor,Vector3(103.577,2.64,52.496))
	route.append_array(_stride(ring.slice(0,j+1),[]))
	route.append_array(_stride(harbor.slice(0,k+1),[]))
	var entered := await _go(route,true)
	_expect(entered and player.is_on_floor(), "Ferry to headland turn via inland stairs and HarborRoad")
	if not entered:
		_result()
		return
	var shore: Array[Vector3] = [harbor[k],Vector3(118,2.6,53),Vector3(125.85,2.6,58.50),Vector3(128,2.6,59),Vector3(130,2.36,58.05),Vector3(131.65,1.17,57.70)]
	for offset in [0., 1.25, -1.25]:
		var strip := shore.duplicate()
		strip[1].z += offset
		strip[2].z += offset
		strip[3].z += offset * .4
		var out_ok := await _go(strip, offset<0)
		_expect(out_ok and player.is_on_floor() and player.position.y>0.5 and player.position.y<1.9, "Ramp to the stones (offset %+.2f), feet at %s" % [offset,player.position])
		strip.reverse()
		_expect(await _go(strip,offset>=0), "Return to turn (offset %+.2f)" % offset)
	var detour: Array[Vector3] = [harbor[k],Vector3(117,2.60,53),Vector3(122.44,2.60,51.55),Vector3(122.36,2.60,49.9)]
	_expect(await _go(detour,false) and player.is_on_floor(),"Visit bench from sea-facing side")
	detour.reverse()
	_expect(await _go(detour,false),"Return through clearing")
	route.reverse()
	_expect(await _go(route,true) and player.is_on_floor() and player.position.distance_to(DOCK)<.48, "Return to ferry by road and stairs")
	_expect(not player.get("is_flying") and longest_air < 15 and max_frame_distance<.25,"Physical movement only, no resets or flight.")
	print("HEADLAND ",passes,"/",checks," distance=",travelled,"m longest air=",longest_air," max tick=",max_frame_distance)
	quit(0 if checks==passes else 1)

