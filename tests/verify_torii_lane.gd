extends "res://tests/verify_lane_walk.gd"
## Real player walk along both connected ends, every arm, shore and back.
## Deliberately tests BOTH ways around the new back court and crosses the
## old school/shop link too. No transform writes, teleporting or path overrides.
func _run()->void:
	var world:Node=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	var r:Dictionary=preload("res://assets/village/lane_walk.json").data.routes
	var w:=_positions(r.west)
	var e:=_positions(r.east)
	var hill:=_positions(r.down)
	var shop:=_positions(preload("res://assets/village/school_grade.json").data.branch)
	# Walk the open portion of the apron past the support post. The old
	# export's centre hits the existing shop pole in the outbound direction.
	for j in range(shop.size()):
		shop[j].z+=.506*smoothstep(-467.37,-465.98,shop[j].x)*(1.-smoothstep(-464.80,-462.9,shop[j].x))
	var start:=player.position
	var run:=OS.get_cmdline_user_args().has("--sprint")
	var lite:=OS.get_cmdline_user_args().has("--court")
	var startp:=Vector3(-598.,21.6,-274.68) if lite else w[0]
	_expect(start.distance_to(startp)<.10 and player.is_on_floor() and not player.is_flying,"real bay entrance or upper street")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			trace=FileAccess.open(arg.trim_prefix("--trace="),FileAccess.WRITE)
			trace.store_line("name,frame,x,y,z,grounded")
	prior=start
	sampling=true
	physics_frame.connect(_sample)
	var approaches:Array[Vector3]=[Vector3(-598.,21.6,-274.68),Vector3(-590,21.6,-274),Vector3(-577,21.6,-274),Vector3(-562,21.6,-274)]
	if not lite:
		if not await _leg("west_climb",w,run):return
	if not await _leg("first_row",approaches,run):return
	var right:Array[Vector3]=[approaches[-1],Vector3(-562,21.6,-269),Vector3(-562.18,22.15,-266.47),Vector3(-564.55,22.4,-265.42),Vector3(-564.65,22.62,-264.35),Vector3(-564.5,23.15,-262.),Vector3(-564.62,23.505,-260.35),Vector3(-567.,23.355,-260.5),Vector3(-568.254,22.928,-261.56)]
	if not await _leg("right_through_white_torii_to_pocket",right,run):return
	if not await _leg("back_through_arch",_back(right),run):return
	var garden:Array[Vector3]=[approaches[-1],Vector3(-562,21.6,-269),Vector3(-562,22.71,-264)]
	garden.append_array(_positions(JSON.parse_string(FileAccess.get_file_as_string("res://proof/torii/measure/garden.json"))).slice(2))
	garden.append(Vector3(-545.13,21.6,-274.))
	if not await _leg("no_arch_garden_link",garden,run):return
	if not await _leg("reverse_garden_link",_back(garden),run):return
	var street:Array[Vector3]=[approaches[-1],Vector3(-551.,21.6,-274.),Vector3(-545.13,21.6,-274.),hill[0]]
	if not await _leg("main_stays_outside_gate",street,run):return
	if not await _leg("bend_to_tide",hill,run):return
	var quay:Array[Vector3]=[hill[-1],Vector3(-522,1.45,-338.8),Vector3(-512.,1.45,-338.8),Vector3(-496.5,1.45,-338.8),hill[-1]]
	if not await _leg("both_directions_of_waterfront",quay,run):return
	if not await _leg("climb_from_tide",_back(hill),run):return
	if lite:
		_expect(longest_air==0,"no airborne frame during the garden route")
		_finish()
		return
	var end:Array[Vector3]=[hill[0],Vector3(-521.,21.6,-274.),Vector3(-510.,21.6,-274.),e[0]]
	if not await _leg("through_to_last_house",end,run):return
	var fork:=_nearest_index(e,shop[-1])
	var cut:=e.slice(0,fork+1)
	cut.append(shop[-1])
	if not await _leg("eastern_turn",cut,run):return
	if not await _leg("down_school_shortcut_to_shop",_back(shop),run):return
	if not await _leg("back_from_shop",shop,run):return
	var east_rest:=e.slice(fork+1)
	if not await _leg("join_the_low_cape_path",east_rest,run):return
	if not await _leg("east_ramp_up",_back(e),run):return
	if not await _leg("east_houses_back",_back(end),run):return
	if not await _leg("reverse_street",_back(street),run):return
	if not await _leg("reverse_first_row",_back(approaches),run):return
	if not await _leg("west_ramp_down",_back(w),run):return
	_expect(player.position.distance_to(start)<.38 and longest_air==0,"back to starting point with zero gap")
	_finish()
