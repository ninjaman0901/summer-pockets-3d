extends "res://tests/verify_gate_attic.gd"
## Extend the real E-in / E-open / E-close / E-open / E-out trip, not a stub.
## Also walk from the left opening to the still life and check the thinnest gap.
func _walk(tag:String,points:Array)->bool:
	if tag=="walk inside to adjacent window":
		var desk:=school.get_node_or_null("AtticDesk") as Node3D
		_expect(desk!=null and desk.get_parent()==school,"table lives in this school attic")
		if not desk:return false
		var kinds:=preload("res://scripts/attic_table.gd").FINISH
		for key in kinds:
			var part:=desk.find_child(key,true,false) as MeshInstance3D
			_expect(part!=null and part.mesh.get_surface_count()==1 and part.material_override.get_shader_parameter("finish")==kinds[key],"physical mesh and finish "+key)
		var ok:=await super._walk("approach the new desk from the entrance",[[8.517,-9.17],[8.801,-11.43]])
		if not ok:return false
		var at:=school.to_local(player.global_position)
		_expect(at.x>8.3 and at.z< -10.81 and _local_eye_points(),"reach the side of the desk on foot")
		var body:=desk.get_node("DeskBody") as StaticBody3D
		var world:=player.get_world_3d().direct_space_state
		var blocked:=0
		for z in [-11.926,-11.65,-11.49,-11.28,-11.054]:
			var ray:=PhysicsRayQueryParameters3D.create(school.to_global(Vector3(8.95,8.761,z)),school.to_global(Vector3(9.761,8.761,z)),1,[player.get_rid()])
			var hit:=world.intersect_ray(ray)
			if not hit.is_empty() and hit.collider==body and absf(school.to_local(hit.position).x-9.269)<.001:
				blocked+=1
		_expect(blocked==5 and body.get_meta("no_landing",false),"desktop has edge collision and cannot be a flight landing")
		var reachable:=true
		for point in [Vector3(-.22,.035,.121),Vector3(-.130,.037,.03),Vector3(.14,.117,.221)]:
			var camera:=root.get_camera_3d()
			var ray:=PhysicsRayQueryParameters3D.create(camera.global_position,desk.to_global(point),1,[player.get_rid(),body.get_rid()])
			if not world.intersect_ray(ray).is_empty():reachable=false
		_expect(reachable,"three unobstructed sight lines from a walking pose")
		# Aim forward into the front edge, release, and walk out along the aisle.
		var v:=school.to_global(Vector3(9.5,8.03,at.z))-player.global_position
		player.rotation.y=atan2(-v.x,-v.z)
		_input_key(KEY_W,true)
		await _wait(22)
		_input_key(KEY_W,false)
		await _wait(8)
		at=school.to_local(player.global_position)
		print("DESK_BUMP foot ",at," clearance ",9.269-at.x)
		_expect(player.is_on_floor() and absf(9.269-at.x-.29)<.024,"capsule stops normally against desk")
		return await super._walk(tag,[[8.117,-10.43],[7.997,-5.57],[4.616,-5.659]])
	return await super._walk(tag,points)
