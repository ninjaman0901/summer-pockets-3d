extends "res://tests/verify_round_island_walk.gd"
## Contact audit of the nine front entries, surface drain and raised service.
## This test is separate from the character route and the visual camera checks.
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(8)
	var staging := island.get_node("Landmarks/MarketLaneDetails") as Node3D
	var ground := island.get_node("IslandTerrain")
	var physics := staging.get_world_3d().direct_space_state
	_expect(staging.find_children("*","StaticBody3D",true,false).is_empty(),"lane details do not invent new blockers")
	for name in ["LaneRunoff","EntryStones","GrateIron","HillWires"]:
		var item := staging.find_child(name,true,false) as MeshInstance3D
		_expect(item != null and item.visible and item.mesh != null, "present: "+name)
		if item==null:
			continue
		var mesh := item.mesh
		var vs: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX]
		var misses := 0
		var samples := 0
		var lo := INF
		var hi := -INF
		if name == "HillWires":
			# The three utility brackets are attached to porch posts.
			for v in vs:
				lo=minf(lo,item.to_global(v).y)
			_expect(lo>6.17,"lowest overhead service y=%.3f" % lo)
			continue
		var door_hits: Dictionary = {}
		var lots: Array = preload("res://assets/village/hamlets.json").data
		for i in range(0,ix.size(),3):
			var a := item.to_global(vs[ix[i]])
			var b := item.to_global(vs[ix[i+1]])
			var c := item.to_global(vs[ix[i+2]])
			var up := absf((b-a).cross(c-a).normalized().y)
			if up<.935:
				continue
			var p := (a+b+c)/3.0
			var hit := physics.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.021,p-Vector3.UP*.165))
			samples+=1
			if hit.is_empty() or not ground.is_ancestor_of(hit.collider):
				misses+=1
				continue
			var lift := p.y-float(hit.position.y)
			lo=minf(lo,lift)
			hi=maxf(hi,lift)
			if name == "EntryStones":
				for n in range(14,23):
					var side := 1 if n<18 else -1
					var x := float(lots[n].p[0])+1.39*side
					var z := float(lots[n].p[2])-2.40*side
					for v in [a,b,c]:
						if abs(v.x-x)<1.0 and (v.z-z)*side>0.0 and (v.z-z)*side<.24:
							door_hits[n]=true
		# Four drain grates have nine transverse and three longitudinal bars,
		# two upward triangles each. Do not assume the same count as paving.
		var count_ok := samples==4*12*2 if name=="GrateIron" else (samples>3000 if name=="LaneRunoff" else samples>145)
		_expect(count_ok and misses==0 and lo>.006 and hi<.147,"%s surface samples=%d misses=%d clearance %.4f–%.4fm"%[name,samples,misses,lo,hi])
		if name=="EntryStones":
			_expect(door_hits.size()==9,"stone aprons meet all %d door sills"%door_hits.size())
	print("MAINLAND ",passes,"/",checks)
	quit(0 if passes==checks else 1)
