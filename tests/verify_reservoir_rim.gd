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

