extends "res://tests/verify_round_island_walk.gd"
## Optional free-flight regression. The production controller's mode request
## is used in lieu of the captured-mouse-only F shortcut on headless backends.
## Every horizontal and vertical move uses public keyboard input.

func _flight_to(p: Vector3) -> bool:
	player.call("request_flight_toggle")
	await _wait(3)
	if not bool(player.get("is_flying")):
		return false
	_input_key(KEY_SHIFT,true)
	_input_key(KEY_W,true)
	var reached:=await _drive_point(p,.22)
	_input_key(KEY_SHIFT,false)
	_input_key(KEY_W,false)
	var lift:Key=KEY_SPACE if player.global_position.y<p.y else KEY_Q
	_input_key(lift,true)
	for i in range(200):
		if absf(player.global_position.y-p.y)<.08:
			break
		await physics_frame
	_input_key(lift,false)
	await _wait(1)
	print("AIR above ",p," feet ",player.global_position)
	player.call("request_flight_toggle")
	await _wait(25)
	return reached and player.is_on_floor() and not bool(player.get("is_flying"))

func _run() -> void:
	var main:=str(ProjectSettings.get_setting("application/run/main_scene"))
	var world:Node3D=load(main).instantiate()
	root.add_child(world)
	await _wait(24)
	player=world.get_node("Player") as CharacterBody3D
	_expect(player.is_on_floor() and player.global_position.distance_to(DOCK)<.1,"normal spawn on dry quay")
	for p:Vector3 in [Vector3(-190.77,7.4,-106.5), Vector3(-201.,7.5,-110.)]:
		var dry:=await _flight_to(p)
		_expect(dry and _horizontal(player.global_position-p).length()<.28 and absf(player.global_position.y-6.65)<.15,"shelter/crest accepts dry landing "+str(player.global_position))
	var crest:=player.global_position
	for p:Vector3 in [Vector3(-201.,6.65,-116.),Vector3(-201.,5.8,-124.),Vector3(-201.,4.9,-116.),Vector3(-327.,5.9,-243.),Vector3(-76.,7.6,150.),Vector3(-267.75,27.90,-164.04)]:
		var ok:=await _flight_to(p)
		_expect(ok and player.global_position.distance_to(crest)<.32,"safe return from %s, expected dry %s actual=%s"%[p,crest,player.global_position])
	# The former school pool is dry cropland in this build. Probe both
	# generations so a phantom water rectangle cannot silently come back.
	var former:=Vector3(-244.8,5.,39.)
	var former_ok:=await _flight_to(former)
	_expect(former_ok and _horizontal(player.position-former).length()<.31 and absf(player.position.y-4.2)<.08,"former school is dry farmland "+str(player.position))
	# A road below pond level outside its footprint must not be blocked.
	var access:=Vector3(-168.,6.6,-98.7)
	var entry:=await _flight_to(access)
	_expect(entry and _horizontal(player.global_position-access).length()<.32 and player.global_position.y<5.5,"lower dry ReservoirWalk still accepts landing "+str(player.global_position))
	player.rotation.y=0.
	_input_key(KEY_SHIFT,true)
	_input_key(KEY_W,true)
	var min_y:=INF
	for i in range(280):
		await physics_frame
		if player.global_position.z < -112.1:
			min_y=minf(min_y,player.global_position.y)
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(16)
	_expect(player.global_position.z < -112.1 and player.global_position.z > -113.8 and min_y>=5.5 and player.is_on_floor(),"east shore stops at dry edge "+str(player.global_position)+" min feet="+str(min_y))
	var bank:=player.global_position
	var bankok:=await _flight_to(Vector3(-168.,6.,-123.))
	_expect(bankok and player.global_position.distance_to(bank)<.32,"last dry bank retained during flight "+str(player.global_position))
	var back:=await _go([access],false)
	_expect(back and player.is_on_floor() and _horizontal(player.global_position-access).length()<.5,"walk away from bank "+str(player.global_position))
	print("SP_P1_AIRWATER ",passes,"/",checks)
	quit(0 if passes==checks else 1)
