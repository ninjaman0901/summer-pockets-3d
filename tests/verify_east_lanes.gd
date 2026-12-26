extends "res://tests/verify_round_island_walk.gd"
## Five separate cross lanes below the school. Initial grounded fixture for
## each street. Never count fixture setup in the walk distance or ticks.
const CROSS:=[
	[Vector2(-236.39,-219.55),Vector2(-236.81,-268.25)],
	[Vector2(-236.51,-237.25),Vector2(-214.76,-236.98)],
	[Vector2(-241.71,-247.52),Vector2(-216.49,-247.22)],
	[Vector2(-245.,-257.32),Vector2(-222.13,-257.89)],
	[Vector2(-245.36,-267.79),Vector2(-227.72,-268.42)]]
func _run()->void:
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island);await _wait(34)
	player=island.get_node("Player")
	var slab:=island.get_node("Landmarks/SchoolBanks/SchoolEastBank/StaticBody3D") as StaticBody3D
	var space:=player.get_world_3d().direct_space_state
	var errors:=0
	for key in range(5):
		var run:=CROSS[key] as Array
		var a:=run[0] as Vector2
		var b:=run[1] as Vector2
		var n:=ceili(a.distance_to(b)/.68)
		var points:Array[Vector3]=[]
		for i in range(n+1):
			var pos:=a.lerp(b,float(i)/n)
			var p:=Vector3(pos.x,0.,pos.y)
			var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*29.,p-Vector3.UP*.5)
			q.exclude=[player.get_rid()]
			var hit:=space.intersect_ray(q)
			for j in 9:
				if hit.is_empty() or hit.collider==slab:break
				var skip:=q.exclude
				skip.append(hit.collider.get_rid())
				q.exclude=skip
				hit=space.intersect_ray(q)
			if hit.is_empty():
				errors+=1
				print("Missing grade ",p)
			else:points.append(hit.position)
		if points.size()<2:continue
		player.global_position=points.front()+Vector3.UP*.135
		player.velocity=Vector3.ZERO
		await _wait(26)
		for j in 2:
			var start:=travelled
			var ok:=await _go(points,j==1)
			var target:Vector3=points.back()
			_expect(ok and player.position.distance_to(target)<.542 and not player.is_flying and player.is_on_floor(),"lane %d reverse=%s actual %.2fm %s goal %s error %.3f"%[key,j==1,travelled-start,player.position,target,player.position.distance_to(target)])
			if not ok:
				for c in player.get_slide_collision_count():
					var edge:=player.get_slide_collision(c)
					print("  stopped by ",edge.get_collider().get_path()," at ",edge.get_position())
				break
			points.reverse()
	_expect(errors==0 and longest_air==0 and max_frame_distance<.14,"grade checks, no airborne frames or jumps")
	print("EAST_LANES ",passes,"/",checks," airborne=",longest_air," max_tick=",max_frame_distance," total_m=",travelled," frames=",frames)
	quit(0 if passes==checks and checks==11 else 1)
