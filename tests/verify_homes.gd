extends "res://tests/verify_singlegrade.gd"
func _run()->void:
	stage=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(stage)
	player=stage.get_node("Player")
	school=stage.get_node("Landmarks/B03_School")
	await _wait(24)
	lastpos=player.position
	physics_frame.connect(_sample)
	_expect("--harbor=pooldescent" in OS.get_cmdline_user_args() and player.is_on_floor(),"20 from gate corner")
	var homes:Array=preload("res://assets/village/lower_lane.json").data.homes
	var seen:=0
	for i in [0,1,2,3,4,10,9,8,7,6,5,11,12,13]:
		var x:float=homes[i][0]
		var z:float=homes[i][2]
		var curb:float=31.4 if i<=4 else (43.05+.041*(minf(x,-18.)+21.50) if i<11 else 50.91-.036*minf(0.,x+21.57))
		var goals:Array=[[x,curb],[x,z]]
		if i==0:goals=[[-13.,30.6],[-15.82,31.19],[x,curb],[x,z]]
		if i==10:goals=[[-48.,31.58],[-46.96,33.88],[-47.44,36.5],[-46.78,41.9],[-60.52,40.85],[x,z]]
		if i==11:goals=[[-21.5,43.0],[-21.43,46.2],[-21.57,50.91],[x,curb],[x,z]]
		if not await _walk("house "+str(i+1),goals,true,.19):
			_quit_test()
			return
		seen+=1
		if not await _walk("curb "+str(i+1),[[x,curb]],false):
			_quit_test()
			return
	print("DOORFRONTS ",seen,"/14")
	_expect(seen==14 and ungrounded==0 and peak<.116,"all house aprons reachable from the same downhill route")
	_quit_test()
