extends "res://tests/verify_round_island_walk.gd"
## Geometry/clearance checks for the authored woodland on the normal island.
## Separate from the timed player traversal; this test does not move the player.
const MARKS = preload("res://assets/village/mountain_grove.json")
const TRAIL = preload("res://assets/village/mountain_route.json")
const ART = preload("res://scripts/mountain_grove.gd")

func _xyz(row:Array) -> Vector3:
	return Vector3(row[0],row[1],row[2])

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node("Player")
	var grove := island.get_node("Landmarks/MountainGrove") as Node3D
	var parent := grove.get_parent() as Node3D
	var count := parent.get_child_count()
	ART.apply_to(parent)
	_expect(parent.get_child_count() == count, "reapplying a grove does not duplicate it")
	var space := grove.get_world_3d().direct_space_state
	var exclude: Array[RID] = []
	for body in grove.find_children("*","StaticBody3D",true,false):
		exclude.append(body.get_rid())
	_expect(exclude.size() > 0,"solid authored trunks, stone alcove, spring")
	for label in ["OldFork","CitronCrown","CitronSprays","StoneAlcove","ThreeStones","RootGarden","TrailWood","ForestCover","HedgeSprays","LayeredHedge","MossStone","NestHouse","SwordGrass","Runnel"]:
		var part := grove.find_child(label,true,false) as MeshInstance3D
		_expect(part != null and part.is_visible_in_tree() and part.mesh.get_surface_count() > 0,label + " visible mesh")
	var marks: Dictionary = MARKS.data
	var misses := 0
	var max_gap := 0.
	var missing_collider := 0
	var ids := {}
	for item in marks.trees:
		var p := _xyz(item.p)
		ids[item.id]=true
		var down := PhysicsRayQueryParameters3D.create(p+Vector3.UP*.32,p-Vector3.UP*.38,1,exclude)
		var hit := space.intersect_ray(down)
		if hit.is_empty():
			misses+=1
			continue
		max_gap = maxf(max_gap,absf(hit.position.y-p.y))
		var ray := PhysicsRayQueryParameters3D.create(p+Vector3.UP*.75-Vector3.RIGHT*.99,p+Vector3.UP*.75,1)
		var trunk := space.intersect_ray(ray)
		if trunk.is_empty() or not grove.is_ancestor_of(trunk.collider):
			print("ROOT MISSING ",item.id," ",p)
			missing_collider+=1
	_expect(ids.size()==marks.trees.size() and ids.has_all(["OldCrown","Fork","NestBox"]),"forest pair separate from the summit citrus")
	_expect(misses==0 and max_gap<.036,"ground contacts %d missing %d largest gap %.4fm"%[marks.trees.size(),misses,max_gap])
	_expect(missing_collider==0,"all stem centers have solid trunks")
	for key in ["nest","alcove","spring_bank","cairn"]:
		var pos := _xyz(marks[key])
		var v := Vector3.UP if key!="nest" else Vector3(-.5,0,-.8)
		var ray := PhysicsRayQueryParameters3D.create(pos+v*1.6,pos-v*.56,1)
		var hit := space.intersect_ray(ray)
		_expect(not hit.is_empty() and grove.is_ancestor_of(hit.collider),key+" solid contact")
	# The falling thread is deliberately not a rigid column. Check the
	# back rock above, then the wet foot against the actual floor here.
	var spring := _xyz(marks.spring)
	var footing := space.intersect_ray(PhysicsRayQueryParameters3D.create(spring+Vector3.UP*.096,spring-Vector3.UP*.22,1,exclude))
	_expect(not footing.is_empty() and absf(footing.position.y-spring.y)<.066,"runnel meets ground, not a suspended rigid column")
	var crown := grove.find_child("CitronCrown",true,false) as MeshInstance3D
	var size := crown.get_aabb().size
	_expect(size.z > 8.5 and size.x > 8.7 and size.y*1.6 < size.z,"broad asymmetrical crown rather than a sphere")
	var road := _positions(TRAIL.data.centerline)
	var extra:=_positions(TRAIL.data.passage)
	var main_count:=road.size()
	road.append_array(extra)
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = player.get_node("Capsule").shape
	query.collision_mask = 1
	var slots := 0
	var clips := 0
	for j in range(road.size()):
		var d := road[mini(j+1,main_count-1 if j<main_count else road.size()-1)]-road[maxi(j-1,main_count if j>=main_count else 0)]
		var n := Vector3(-d.z,0,d.x).normalized()
		for off in [-1.75,-1.25,0.,1.25,1.75]:
			var q := road[j]+n*float(off)*(.31 if j>=470 else 1.)
			query.transform = Transform3D(Basis.IDENTITY,q+Vector3.UP*.93)
			slots+=1
			for touched in space.intersect_shape(query,8):
				if grove.is_ancestor_of(touched.collider):
					if clips<6:
						print("PATH OVERLAP ",q," side ",off)
					clips+=1
	_expect(slots>4000 and clips==0,"cleared player capsule slots %d, blocked %d"%[slots,clips])
	print("MOUNTAIN_GROVE ",passes,"/",checks)
	quit(0 if checks==passes else 1)

