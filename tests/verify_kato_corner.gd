extends "res://tests/verify_kato_links.gd"
## Native swept checks at the measured pole and each side of the last lane.
## Offset paths are driven with W; only each pair's start is placed separately.

func _parallel(path:Array[Vector3],width:float)->Array[Vector3]:
	var result:Array[Vector3]=[]
	for i in path.size():
		var delta:Vector3=path[mini(path.size()-1,i+1)]-path[maxi(0,i-1)]
		var across:=Vector3(delta.z,0.,-delta.x).normalized()
		result.append(path[i]+across*width)
	return result

func _clearance(tag:String,path:Array[Vector3])->void:
	var world:=player.get_world_3d().direct_space_state
	var count:=0
	var narrow:=2.2
	var closest:=Vector3.ZERO
	var body_name:=""
	for j in range(1,path.size()):
		var a:=path[j-1]
		var b:=path[j]
		var d:=b-a
		var side:=Vector3(d.z,0.,-d.x).normalized()
		var n:=maxi(1,ceili(Vector2(d.x,d.z).length()/.125))
		for k in n:
			var at:=a.lerp(b,float(k)/n)
			for h in [.48,.91,1.46]:
				var source:=at+Vector3.UP*float(h)
				for signum in [-1.,1.]:
					var q:=PhysicsRayQueryParameters3D.create(source,source+side*float(signum)*2.2,1,[player.get_rid()])
					var hit:=world.intersect_ray(q)
					count+=1
					if not hit.is_empty():
						var space:=source.distance_to(hit.position)
						if space<narrow:
							narrow=space
							closest=hit.position
							body_name=String(hit.collider.name)
	print("WIDTH ",tag," probes=",count," first_wall=",body_name," at=",closest," min_m=",narrow)
	_expect(narrow>.29 and narrow<2.2,"actual central capsule clearance: "+tag)

func _run()->void:
	map_data=DATA.data
	island=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(island)
	await _wait(42)
	player=island.get_node("Player")
	var s:Dictionary=ROUTES.data
	var lane:=_positions(s.final)
	var rise:=_positions(s.alleys[2]).slice(1,5)
	_clearance("pole",rise)
	_clearance("lane",lane)
	for side in [-1.,1.]:
		await _pair("upper pole off-centre %.2fm" % (side*.165),_parallel(rise,side*.165))
		await _pair("gate approach off-centre %.2fm" % (side*.41),_parallel(lane,side*.41))
	_expect(longest_air==0 and max_frame_distance<.18,"no air or foot displacement spike on either shoulder")
	var wall_hits:=0
	var pole_hits:=0
	var world:=player.get_world_3d().direct_space_state
	for j in 3:
		# These short sweeps must terminate on our grounded wood screen (not
		# at the gate post, in open air, or on a house across the island).
		var pos:=Vector3(-325.82,5.883,46.77)
		var aim:=Vector3(-314.42,5.69+.14*(j-1),48.16+.38*(j-1))
		var beam:=PhysicsRayQueryParameters3D.create(pos,aim,1,[player.get_rid()])
		var touch:=world.intersect_ray(beam)
		if not touch.is_empty() and String(touch.collider.name).begins_with("PortAlleysSolids"):
			print("GATE_VIEW ",j," ",touch.position)
			if absf(touch.position.x+315.92)<.23:wall_hits+=1
	for h in [.14,.39,.72,1.06]:
		var a:=Vector3(-36.30,21.397+h,6.)
		var b:=Vector3(-37.12,a.y,a.z)
		var contact:=world.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,[player.get_rid()]))
		if not contact.is_empty():
			print("POLE_EDGE h=",h," to_sleeve_m=",absf(contact.position.x-a.x))
			if absf(contact.position.x+37.)<.19 and absf(contact.position.x-a.x)>.49:pole_hits+=1
	_expect(wall_hits==3,"three eye-height lines through the opening to the opposite board wall")
	_expect(pole_hits==4,"utility sleeve stays outside the pedestrian capsule")
	print("KATO_CORNER ",passes,"/",checks," walked_m=",travelled," frames=",frames," longest_air=",longest_air," max_frame_m=",max_frame_distance)
	quit(0 if passes==checks and checks>=13 else 1)

