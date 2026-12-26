extends "res://tests/verify_round_island_walk.gd"
## Geometry/clearance tests for the original JettyLane approach.
## The long character walk and screenshots are separate tests.
func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(18)
	var terrain := island.get_node("IslandTerrain") as Node3D
	var track := island.get_node("Landmarks/FishingTrack") as Node3D
	var state := track.get_world_3d().direct_space_state
	var old := terrain.find_child("JettyLane",true,false) as MeshInstance3D
	var untouched := terrain.find_child("FishingLane",true,false) as MeshInstance3D
	_expect(not old.visible and untouched.visible,"JettyLane only; unrelated village walk is untouched")
	_expect(not track.find_children("*","StaticBody3D",true,false).is_empty(),"solid edges for walls, trees, sign and rope")
	var mesh := track.find_child("ShellTrack",true,false) as MeshInstance3D
	var vs: PackedVector3Array = mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var ix: PackedInt32Array = mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX]
	var lo := INF
	var hi := -INF
	var misses := 0
	var joined := 0
	var bad_join := 0
	var center := Vector3(-252.0,2.25,-292.0)
	var forward := Vector3(.3705,0,-.9288)
	var shelf := island.get_node("Landmarks/OuterShelf") as Node3D
	var taper := shelf.find_child("ShelfFloor",true,false) as StaticBody3D
	_expect(is_instance_valid(taper), "shelf tapers onto the existing grade")
	var bad_normals := 0
	var buried := 0
	var test_area := 0.0
	for i in range(0,ix.size(),3):
		var a := mesh.to_global(vs[ix[i]])
		var b := mesh.to_global(vs[ix[i+1]])
		var c := mesh.to_global(vs[ix[i+2]])
		var dir := (c-a).cross(b-a)
		test_area += dir.length()*.5
		if dir.y <= 0.0:
			bad_normals += 1
		var p := (a+b+c)/3.0
		var ray := PhysicsRayQueryParameters3D.create(p+Vector3.UP*.046,p-Vector3.UP*.1)
		var hit := state.intersect_ray(ray)
		# The new 55 cm taper lifts the feet from the existing terrain to
		# the shelf plane. Verify its narrow bounds, then sample the actual
		# terrain beneath. Never skip a terrain or support check at the seam.
		if is_instance_valid(taper) and not hit.is_empty() and hit.collider == taper:
			var axial := (p-center).dot(forward)
			var offset := (p-center).dot(Vector3(forward.z,0,-forward.x))
			var top := p.y-float(hit.position.y)
			joined+=1
			if axial<-.56 or axial>.005 or absf(offset)>1.73 or top<-.01 or top>.084:
				bad_join+=1
			ray.exclude = [taper.get_rid()]
			hit = state.intersect_ray(ray)
		if hit.is_empty() or not terrain.is_ancestor_of(hit.collider):
			misses+=1
			continue
		var lift := p.y-float(hit.position.y)
		buried += int(lift<0)
		lo=minf(lo,lift)
		hi=maxf(hi,lift)
	print("SHELL terrain samples=%d missed=%d inturned=%d taper=%d min=%.4fm max=%.4fm area=%.1fm²"%[ix.size()/3,misses,bad_normals,buried,lo,hi,test_area])
	_expect(ix.size()>80000 and misses==0 and lo>-.042 and hi<.085,"fitted shoulders have no lift or gaps; last few cm deliberately tucked in")
	_expect(bad_normals==0,"all faces wound up")
	var old_v: PackedVector3Array = old.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var matched := 0
	var probes := 0
	var seam_error := 0.0
	var seam := PackedVector3Array()
	_expect(joined>0 and bad_join==0,"bounded seam taper, surfaces %d, bad contacts %d"%[joined,bad_join])
	for p in vs:
		var q := mesh.to_global(p)
		if absf((q-center).dot(forward)) < .04:
			seam.append(q)
	for v in old_v:
		var q := old.to_global(v)
		if absf((q-center).dot(forward)) > .04:
			continue
		probes+=1
		var nearest := INF
		for p in seam:
			nearest=minf(nearest,q.distance_to(p))
		seam_error=maxf(seam_error,nearest)
		matched+=int(nearest<.004)
	print("SHELL original end vertices %d/%d; max drift %.5fm"%[matched,probes,seam_error])
	_expect(matched==33 and probes==33,"precise original end profile where the stone shelf starts")
	var path := _positions(preload("res://assets/village/terrain_contract.json").data.trails.JettyLane)
	var check := PhysicsShapeQueryParameters3D.new()
	check.shape = island.get_node("Player/Capsule").shape
	check.collision_mask=1
	var clips := 0
	var slots := 0
	for j in range(1,path.size()):
		var edge := (path[j]-path[j-1]).normalized()
		var side := Vector3(edge.z,0.0,-edge.x).normalized()
		for t in range(4):
			for off in [-1.25,-.75,0,.75,1.25]:
				var p := path[j-1].lerp(path[j],t*.25)+side*float(off)
				check.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*0.93)
				slots+=1
				for found in state.intersect_shape(check,4):
					if track.is_ancestor_of(found.collider):
						if clips<12:
							print("SHELL blocking safety strip at ",p," side ",off)
						clips+=1
	_expect(clips==0,"full capsule slots %d, blocked %d"%[slots,clips])
	print("SHELL ",passes,"/",checks)
	quit(0 if passes==checks else 1)
