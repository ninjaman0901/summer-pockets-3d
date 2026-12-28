extends "res://tests/verify_live_stoops.gd"
## Actual input, same player all the way. Not an interior or wall-entry test.
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(45)
	player=world.get_node("Player")
	var tour:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://tests/seahouse_doors.json"))
	var start:=player.global_position
	_expect("--harbor=pooldescent" in OS.get_cmdline_user_args() and start.distance_to(Vector3(-285.73503,24.34096,-175.46806))<.19 and player.is_on_floor(),"natural poolside start")
	var space:=player.get_world_3d().direct_space_state
	var outbound:Array[Vector3]=[]
	var count:=0
	var probes:=0
	var safe:=0
	prior_y=start.y
	inside_test=true
	for k:String in ["school","Hm64","west","Hm65","east","Hm66"]:
		var q:=_positions(tour[k])
		var a:=q[0]
		var b:=q[-1]
		var to_door:=k.begins_with("Hm")
		if to_door:
			outbound.append(a)
			for i in range(1,q.size()):
				for j in range(4):
					for off in [-.29,0.,.29]:
						var p:=q[i-1].lerp(q[i],.25*j)+Vector3.RIGHT*float(off)
						var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.44,p-Vector3.UP*.44,1,[player.get_rid()])
						var hit:=space.intersect_ray(ray)
						probes+=1
						if hit and "IslandGround" in String(hit.collider.get_path()) and absf(hit.position.y-p.y)<.085 and hit.normal.y>.962:safe+=1
			var to:=Vector3(b.x,4.23,-198.74)
			var face:=space.intersect_ray(PhysicsRayQueryParameters3D.create(a+Vector3.UP*1.65,to,1,[player.get_rid()]))
			var seen:bool=not face.is_empty() and "TimberHull" in String(face.collider.get_path()) and absf(face.position.z+198.91)<.04
			_expect(seen,"%s street ray reaches the front hull: %s"%[k,face.get("position")])
		else:outbound.append_array(q)
		var done:=await _go(q,false)
		var here:=player.global_position
		var ok:bool=done and player.is_on_floor() and not player.is_flying and _horizontal(here-b).length()<.31 and absf(here.y-b.y)<.14 and air_ticks==0
		if ok and to_door:
			q.reverse()
			ok=await _go(q,false) and player.is_on_floor() and player.global_position.distance_to(a)<.33 and air_ticks==0
			if ok:count+=1
		_expect(ok,"%s goal=%s actual=%s return=%s air=%d m=%.3f"%[k,b,here,player.global_position,air_ticks,travelled])
		if not ok:break
	_expect(probes==612 and safe==probes,"native terrain heel support %d / %d (+/-29cm)"%[safe,probes])
	outbound.reverse()
	var back:bool=count==3 and await _go(outbound,false)
	inside_test=false
	_expect(back and player.is_on_floor() and not player.is_flying and air_ticks==0 and longest_air==0 and max_frame_distance<.135 and player.global_position.distance_to(start)<.32,"continuous three-front visit and return by the same route")
	print("SEAHOUSE_DOORS ",passes,"/",checks," visits=",count," frames=",frames," length=",travelled," air=",air_ticks," step=",max_frame_distance)
	quit(0 if checks==passes else 1)
