extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var ground := preload("res://assets/village/ground.glb").instantiate() as Node3D
	root.add_child(ground)
	await physics_frame
	await physics_frame
	var space := ground.get_world_3d().direct_space_state
	var model: Dictionary = preload("res://assets/village/terrain_contract.json").data
	var lines: Dictionary = model.trails.duplicate()
	lines["IslandRingRoad"] = model.ring_centerline_xyz
	var total := 0.0
	var below := 0.0
	var widths: Dictionary = preload("res://assets/village/footways.json").data
	var missing := 0
	var count := 0
	for key in lines:
		# Use the original lowland cohort so its elevation regression remains comparable.
		if key != "IslandRingRoad" and float(model.road_widths_m[key]) < 6.0:
			continue
		var mesh := ground.find_child("ValleyRoad" if key=="ValleyNorth" else key,true,false) as MeshInstance3D
		if mesh==null or not widths.has(key) or float(widths[key]) >= 4.0:
			push_error("Missing pavement "+key)
			quit(1)
			return
		count+=1
		var row: Array = lines[key]
		for i in range(1,row.size()):
			var start := Vector2(row[i-1][0],row[i-1][2])
			var end := Vector2(row[i][0],row[i][2])
			var p := start.lerp(end,.5)
			var d := start.distance_to(end)
			total+=d
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x,80,p.y),Vector3(p.x,-2,p.y)))
			if hit.is_empty() or hit.position.y<1.0:
				missing+=1
				continue
			if hit.position.y<=6.0:
				below+=d
	print("Lowland footways ",count," routes, length ",total," m, below or at 6m ",below," m, missing ",missing)
	quit(0 if count>=10 and total>3000 and below/total>.94 and missing==0 else 1)
