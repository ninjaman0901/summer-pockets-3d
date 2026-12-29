extends SceneTree
## Test the imported inland water against the collision triangles actually walked.
## This targets the production village terrain, not the older P0 substrate.
## godot --headless --path . --script res://tests/verify_reservoir_rim.gd

var problems: Array[String] = []

func _initialize() -> void:
	_check.call_deferred()

func _check() -> void:
	var world := Node3D.new()
	root.add_child(world)
	var terrain := preload("res://assets/village/ground.glb").instantiate() as Node3D
	world.add_child(terrain)
	# The active lakebed is the northern half-metre mantle. Keep the original
	# production ground too: any stale terrain protruding through it is real.
	var mantle:=preload("res://assets/village/NorthRevival.glb").instantiate() as Node3D
	world.add_child(mantle)
	# Pond1 in the original field intersects the active K school apron.
	# Gating this check on the buried substrate alone used to report the
	# deliberate 1.6 m cut under the campus as shoreline exposed to air.
	var frontage:=preload("res://assets/village/CampusEntryGround.glb").instantiate() as Node3D
	frontage.position=Vector3(-297.,26.4,-146.)
	frontage.rotation.y=PI
	world.add_child(frontage)
	await physics_frame
	await physics_frame
	var space := world.get_world_3d().direct_space_state
	for pond_name in ["Pond0", "Pond1", "Pond2"]:
		var pond := terrain.find_child(pond_name, true, false) as MeshInstance3D
		if not pond or not pond.mesh:
			problems.append("%s is missing" % pond_name)
			continue
		var counts := {}
		var points := {}
		var faces := pond.mesh.get_faces()
		for i in range(0, faces.size(), 3):
			for e in range(3):
				var a: Vector3 = pond.to_global(faces[i+e])
				var b: Vector3 = pond.to_global(faces[i+(e+1)%3])
				var key := [a,b] if a < b else [b,a]
				counts[key] = counts.get(key, 0) + 1
		if pond_name=="Pond0":
			var underwater:=0
			var native:=0
			var clipping:=0
			for v:Vector3 in faces:
				var sample_point:=pond.to_global(v)
				var vertical:=PhysicsRayQueryParameters3D.create(sample_point+Vector3.UP*36.,sample_point-Vector3.UP*7.)
				var bed:=space.intersect_ray(vertical)
				if not bed.is_empty() and bed.collider.get_parent().name=="OReturnHill":
					native+=1
					if bed.position.y<sample_point.y-.01:underwater+=1
				else:clipping+=1
			print("NORTH_BASIN mantle_hits=",native," underwater=",underwater," unseated=",clipping)
			if clipping!=0 or underwater<3000:problems.append("water covers missing/wrong surface")
		var rim := 0
		var probes := 0
		var bad := 0
		var worst := Vector3.ZERO
		var min_clearance := INF
		for edge in counts:
			if counts[edge] == 2:
				continue
			if counts[edge] != 1:
				problems.append("%s nonmanifold edge" % pond_name)
				continue
			rim += 1
			for v in edge:
				points[v] = points.get(v, 0) + 1
			var a: Vector3 = edge[0]
			var b: Vector3 = edge[1]
			var n := maxi(2, ceili(a.distance_to(b)/0.25))
			for k in range(n+1):
				var p := a.lerp(b,float(k)/n)
				var ray := PhysicsRayQueryParameters3D.create(p+Vector3.UP*12.,p-Vector3.UP*7.)
				var ground := space.intersect_ray(ray)
				probes += 1
				if ground.is_empty():
					bad += 1
					continue
				var clearance: float = ground.position.y - p.y
				if clearance < min_clearance:
					min_clearance = clearance
					worst = p
				if clearance < .035:
					bad += 1
		for p in points:
			if points[p] != 2:
				problems.append("%s unclosed boundary at %s" % [pond_name,p])
		if bad > 0 or rim < 12 or probes < 50:
			problems.append("%s %s weak rim probes, worst=%s" % [pond_name,bad,worst])
		print("%s: %s triangles; %s edges, %s probes, bad=%s, minimum bank overlap=%.4fm" %
			[pond_name, faces.size()/3, rim, probes, bad, min_clearance])
	for msg in problems.slice(0,8):
		printerr(msg)
	quit(0 if problems.is_empty() else 1)

