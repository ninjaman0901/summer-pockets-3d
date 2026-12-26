extends "res://tests/verify_round_island_walk.gd"
## Start at the existing JettyLane junction once. Drive the regular player
## through the winding shoulder, both rooms and back without further warps.
## godot --headless --fixed-fps 60 --path . --script res://tests/verify_outer_shelf.gd
const BRANCH := [
	[-252.0,-292.0],[-251.1,-294.0],[-249.1,-296.1],[-246.9,-299.15],
	[-244.15,-301.9],[-242.7,-305.2],[-242.1,-309.7],[-241.5,-312.3],
	[-241.74,-315.6],[-242.35,-317.1],[-243.39,-318.38],[-245.45,-318.69]]
# Independent survey points in world metres. Both ends coincide with the
# original route, but the old full-width seaward dyke must not remain below.
const SHORE := Vector3(-242.75,2.63,-305.215)
const ROCK := Vector3(-241.52,1.45,-312.35)

func _test_open_span(space:PhysicsDirectSpaceState3D) -> void:
	var right:=(ROCK-SHORE).cross(Vector3.UP).normalized()
	for opening in range(4):
		var p:=SHORE.lerp(ROCK,(opening+0.5)/4.0)
		var clear:=true
		for side:float in [-1.0,1.0]:
			var lane:=p+right*side*.67
			var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(lane+Vector3.UP*.1,lane-Vector3.UP*.1))
			if hit.is_empty() or hit.collider.name!=&"ShelfFloor" or hit.position.distance_to(lane)>.005:
				clear=false
			var out:=p+right*side*1.03
			var old:=space.intersect_ray(PhysicsRayQueryParameters3D.create(out+Vector3.UP*.32,out-Vector3.UP*.42))
			if not old.is_empty():clear=false
		# A low casting lip is acceptable; wall, fence or invisible barrier are not.
		for lift:float in [.29, .55, 1.25, 1.7, -.63]:
			var q:=p+Vector3.UP*lift
			var ray:=PhysicsRayQueryParameters3D.create(q-right*1.08,q+right*1.08)
			ray.hit_back_faces=true
			if not space.intersect_ray(ray).is_empty():clear=false
		_expect(clear,"open cell "+str(opening+1)+", narrow deck, clear air on both sides and below")
	for pier in range(1,4):
		var p:=SHORE.lerp(ROCK,pier/4.0)-Vector3.UP*.8
		var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p-right,p+right))
		_expect(not hit.is_empty() and hit.collider.name==&"CapeRock","pier under joint "+str(pier))

func _edge_on_foot(sign_x:float, sprint:bool) -> void:
	var right:=(ROCK-SHORE).cross(Vector3.UP).normalized()*sign_x
	var center:=SHORE.lerp(ROCK,.5)
	var close_enough:=await _go([center],false)
	player.rotation.y=atan2(-right.x,-right.z)
	_input_key(KEY_SHIFT,sprint)
	_input_key(KEY_W,true)
	var continuously_supported:=true
	var reached:=0.
	for i in range(55):
		var prev:=player.global_position
		await physics_frame
		var foot:=player.global_position
		reached=maxf(reached,(foot-center).dot(right))
		if not player.is_on_floor() or player.is_flying or foot.y<1.60 or foot.distance_to(prev)>.14:
			continuously_supported=false
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(10)
	var recovered:=await _go([center],false)
	_expect(close_enough and continuously_supported and reached>.32 and reached<.81 and recovered and player.is_on_floor(),
		"physical edge: direction="+str(sign_x)+" sprint="+str(sprint)+" furthest="+str(reached)+" m; walked back")

func travel(label:String, steps:Array, fast:bool=false) -> bool:
	var points:Array[Vector3]=[]
	for point in steps:
		points.append(Vector3(point[0],0.,point[1]))
	var ok:=await _go(points,fast)
	ok=ok and not player.is_flying and player.is_on_floor() and _horizontal(points[-1]-player.global_position).length()<.59
	_expect(ok,label+" stopped at "+str(player.global_position))
	return ok

func _run() -> void:
	var scene:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(scene)
	await _wait(24)
	player=scene.get_node("Player")
	var coast:=scene.get_node_or_null("Landmarks/OuterShelf") as Node3D
	if not coast:
		_expect(false,"OuterShelf missing from main scene")
		quit(1)
		return
	var statics:=coast.find_children("*","StaticBody3D",true,false)
	_expect(statics.size()>=3,"walkway, rock and wall physics present")
	var space:=coast.get_world_3d().direct_space_state
	_test_open_span(space)
	var pavement:=coast.find_child("SeaApron",true,false) as MeshInstance3D
	var verts:PackedVector3Array=pavement.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var idx:PackedInt32Array=pavement.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX]
	var mismatch:=0
	var checked:=0
	for i in range(0,idx.size(),3):
		var p := pavement.to_global((verts[idx[i]]+verts[idx[i+1]]+verts[idx[i+2]])/3.)
		var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.004,p-Vector3.UP*.005)
		var hit:=space.intersect_ray(q)
		if hit.is_empty() or not coast.is_ancestor_of(hit.collider) or hit.normal.y<.94:
			mismatch+=1
		checked+=1
	_expect(checked>=45 and mismatch==0,"walking surface and collisions agree within 5 mm, cells="+str(checked)+" missed="+str(mismatch))
	for x in [-245.45,-251.51]:
		var ray:=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,3.1,-318.62),Vector3(x,3.1,-314.04)))
		_expect(ray.is_empty(),"real door at "+str(x))
	var back:=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(-245.45,3.1,-315.85),Vector3(-245.45,3.1,-312.96)))
	_expect(back.is_empty(),"open rear window")
	var side:=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(-245.45,3.15,-315.31),Vector3(-242.0,3.15,-315.31)))
	_expect(side.is_empty(),"side window")
	var road:=_positions(preload("res://assets/village/terrain_contract.json").data.trails.JettyLane)
	player.global_position=road[0]+Vector3.UP*.16
	player.velocity=Vector3.ZERO
	await _wait(24)
	_expect(await _go(_stride(road,[]),true),"the full JettyLane spur to the new junction")
	await travel("approach on foot",BRANCH.slice(0,7))
	for sprint:bool in [false,true]:
		for side_x:float in [-1.,1.]:
			await _edge_on_foot(side_x,sprint)
	await travel("continue to both shelters",BRANCH.slice(6))
	await travel("north room",[[-245.45,-316.5],[-245.45,-314.17]])
	await travel("branch to the second opening",[[-245.45,-318.39],[-248.4,-318.99],[-251.50,-318.56]])
	await travel("south room",[[-251.50,-316.15],[-251.5,-314.35]])
	await travel("out to open fishing stone",[[-251.5,-318.6],[-249.0,-319.35],[-247.3,-320.48]])
	await travel("return from stone",[[-246.0,-319.50],[-245.45,-318.69]])
	var path:=BRANCH.duplicate()
	path.reverse()
	await travel("running return",path,true)
	road.reverse()
	_expect(await _go(_stride(road,[]),false),"walk inland along JettyLane")
	_expect(longest_air<8 and max_frame_distance<.25,"continuous dry floor, no warps")
	print("OUTER_SHELF ",passes,"/",checks," steps=",frames," distance=",travelled," max_step=",max_frame_distance," max_air=",longest_air)
	quit(0 if checks==passes else 1)

