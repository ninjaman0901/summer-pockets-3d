extends "res://tests/verify_round_island_walk.gd"
## Actual F-mode landings, shore rejection, and release from the dry bank.
## Every movement uses public keyboard input; no forced placement.
const BASIN_SHIFT := Vector3(-350.,0.,-156.)

func _flight_to(p: Vector3) -> bool:
	player.call("request_flight_toggle")
	await _wait(3)
	if not bool(player.get("is_flying")):
		return false
	_input_key(KEY_SHIFT,true)
	_input_key(KEY_W,true)
	# _drive_point has a per-waypoint time limit, not a range limit on flight.
	# Fly a single uninterrupted line in sub-220 m hops; do NOT land in between.
	var start:=player.global_position
	var legs:=maxi(1,ceili(_horizontal(p-start).length()/220.))
	var reached:=true
	for i in range(1,legs+1):
		if not await _drive_point(start.lerp(p,float(i)/legs),.22):
			reached=false
			break
	_input_key(KEY_SHIFT,false)
	_input_key(KEY_W,false)
	var lift:Key=KEY_SPACE if player.global_position.y<p.y else KEY_Q
	_input_key(lift,true)
	var cap:=maxi(200,ceili(absf(player.global_position.y-p.y)*60./8.)+12)
	for i in range(cap):
		if absf(player.global_position.y-p.y)<.08:
			break
		await physics_frame
	_input_key(lift,false)
	await _wait(1)
	reached=reached and absf(player.global_position.y-p.y)<.09 and _horizontal(player.global_position-p).length()<.25
	print("AIR above ",p," feet ",player.global_position)
	player.call("request_flight_toggle")
	await _wait(25)
	return reached and player.is_on_floor() and not bool(player.get("is_flying"))

func _floor_hit(x:float,z:float)->Dictionary:
	var ray:=PhysicsRayQueryParameters3D.create(Vector3(x,74.,z),Vector3(x,-3.,z),1,[player.get_rid()])
	ray.hit_back_faces=true
	return player.get_world_3d().direct_space_state.intersect_ray(ray)

func _run() -> void:
	var main:=str(ProjectSettings.get_setting("application/run/main_scene"))
	var world:Node3D=load(main).instantiate()
	root.add_child(world)
	await _wait(24)
	player=world.get_node("Player") as CharacterBody3D
	_expect(player.is_on_floor() and player.global_position.distance_to(DOCK)<.1,"normal spawn on dry quay")
	var inland=player.get("_inland")
	var old_wet:=Vector3(-190.4,1.8,-136.4)
	_expect(inland.submerged(old_wet+BASIN_SHIFT) and not inland.submerged(old_wet),"Pond0 wet mask follows the new bed, not the school foothill")
	for p:Vector3 in [Vector3(-190.77,7.4,-106.5)+BASIN_SHIFT, Vector3(-201.,7.5,-110.)+BASIN_SHIFT]:
		var dry:=await _flight_to(p)
		_expect(dry and _horizontal(player.global_position-p).length()<.28 and absf(player.global_position.y-6.65)<.15,"shelter/crest accepts dry landing "+str(player.global_position))
	var crest:=player.global_position
	# First three are Pond0 (including a submerged request). The other two
	# original ponds and the separate working school pool remain untouched.
	for p:Vector3 in [Vector3(-201.,6.65,-116.)+BASIN_SHIFT,Vector3(-201.,5.8,-124.)+BASIN_SHIFT,Vector3(-201.,4.9,-116.)+BASIN_SHIFT,Vector3(-327.,5.9,-243.),Vector3(-76.,7.6,150.),Vector3(-267.75,27.90,-164.04)]:
		var ok:=await _flight_to(p)
		_expect(ok and player.global_position.distance_to(crest)<.32,"safe return from %s, expected dry %s actual=%s"%[p,crest,player.global_position])
	# Positive control: an actual landing at the former bed, not only a
	# negative check of the wet mask or a ray through a replacement veneer.
	var soil:=_floor_hit(old_wet.x,old_wet.z)
	_expect(not soil.is_empty() and soil.collider.get_parent().name=="IslandGround","old basin is native soil")
	if not soil.is_empty():
		var ground:Vector3=soil.position
		var restored:=await _flight_to(ground+Vector3.UP*.84)
		_expect(restored and ground.y>5.5 and _horizontal(player.position-ground).length()<.32 and absf(player.position.y-ground.y)<.21 and not inland.submerged(player.position),"old bed is dry, raised and landable "+str(player.position))
	var former:=Vector3(-244.8,5.,39.)
	var former_ok:=await _flight_to(former)
	_expect(former_ok and _horizontal(player.position-former).length()<.31 and absf(player.position.y-4.2)<.08,"former school is dry farmland "+str(player.position))
	# Preserve the low path test independently of the new shoreline.
	var low:=Vector3(-168.,6.6,-98.7)
	var low_ok:=await _flight_to(low)
	_expect(low_ok and _horizontal(player.global_position-low).length()<.32 and player.global_position.y<5.5,"lower dry ReservoirWalk still accepts landing "+str(player.global_position))
	var access:=Vector3(-518.,7.,-258.)
	var east:=_floor_hit(access.x,access.z)
	_expect(not east.is_empty(),"east approach has real support")
	if not east.is_empty():
		access.y=east.position.y+.87
	var entry:=await _flight_to(access)
	_expect(entry and _horizontal(player.global_position-access).length()<.32 and not inland.submerged(player.position),"east shoulder accepts dry landing "+str(player.global_position))
	player.rotation.y=0.
	_input_key(KEY_SHIFT,true)
	_input_key(KEY_W,true)
	var min_y:=INF
	var wet_steps:=0
	for i in range(280):
		await physics_frame
		if player.global_position.z < -268.1:
			min_y=minf(min_y,player.global_position.y)
		if inland.submerged(player.position):wet_steps+=1
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(16)
	_expect(player.global_position.z < -268.1 and player.global_position.z > -269.8 and min_y>=5.5 and wet_steps==0 and player.is_on_floor(),"east shore stops at dry edge "+str(player.global_position)+" min feet="+str(min_y))
	var bank:=player.global_position
	var bankok:=await _flight_to(Vector3(-518.,6.,-279.))
	_expect(bankok and player.global_position.distance_to(bank)<.32,"last dry bank retained during flight "+str(player.global_position))
	var back:=await _go([access],false)
	_expect(back and player.is_on_floor() and _horizontal(player.global_position-access).length()<.5,"walk away from bank "+str(player.global_position))
	print("SP_P1_AIRWATER ",passes,"/",checks)
	quit(0 if passes==checks else 1)
