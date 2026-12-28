extends "res://tests/verify_live_stoops.gd"
## Home approaches: each test starts on a street, not at a doorstep.
## Cross-cluster trips and the tour are separate continuous tests.
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(38)
	player=world.get_node("Player")
	var paths:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://tests/home_wear.json"))
	if "--tour" in OS.get_cmdline_user_args():
		await _tour(paths)
		return
	var only:Array=[]
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--only="):only=Array(arg.trim_prefix("--only=").split(","))
	for k:String in paths:
		if only and k not in only:continue
		var line:=_positions(paths[k])
		var a:=line[0]
		var b:=line[-1]
		player.global_position=a+Vector3.UP*.18
		player.velocity=Vector3.ZERO
		await _wait(32)
		var start:=player.global_position
		air_ticks=0
		prior_y=start.y
		peak_drop=0.
		inside_test=true
		var up:=await _go(line,false)
		var turn:=player.global_position
		var down:=false
		if up:
			line.reverse()
			down=await _go(line,false)
		inside_test=false
		var finish:=player.global_position
		var ok:bool=up and down and player.is_on_floor() and not player.is_flying and _horizontal(start-a).length()<.18 and absf(start.y-a.y)<.18 and _horizontal(turn-b).length()<.35 and absf(turn.y-b.y)<.20 and _horizontal(finish-a).length()<.38 and absf(finish.y-a.y)<.22 and air_ticks==0
		_expect(ok,"%s walk=%s return=%s air=%d dy=%.4f start=%s goal=%s turn=%s end=%s"%[k,up,down,air_ticks,peak_drop,start,b,turn,finish])
	print("FRONT_WEAR ",passes,"/",checks," frames=",frames," length=",travelled," unsupported=",longest_air," max_tick=",max_frame_distance)
	quit(0 if passes==checks and checks>0 else 1)

## One unmodified pooldescent spawn through all three inhabited districts.
## Visits the 46 real front landings, not the interiors. No teleports.
func _tour(paths:Dictionary)->void:
	var tour:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://tests/home_tour.json"))
	var start:=player.global_position
	_expect("--harbor=pooldescent" in OS.get_cmdline_user_args() and start.distance_to(Vector3(-285.73503,24.34096,-175.46806))<.19 and player.is_on_floor(),"ordinary start at pool corner")
	prior_y=start.y
	inside_test=true
	var expected:=46
	var seen:=0
	for k:String in tour:
		var line:=_positions(tour[k])
		var dest:=line.back() as Vector3
		var reached:=await _go(line,false)
		var here:=player.global_position
		var ok:bool=reached and player.is_on_floor() and not player.is_flying and _horizontal(here-dest).length()<.35 and absf(here.y-dest.y)<.20
		if k!="Home" and ok:
			seen+=1
			var exit:=_positions(paths[k])
			exit.reverse()
			ok=await _go(exit,false) and player.is_on_floor() and player.global_position.distance_to(exit[-1])<.38
		_expect(ok,"%s visited=%d m=%.3f air=%d step=%.4f goal=%s arrived=%s back=%s"%[k,seen,travelled,air_ticks,peak_drop,dest,here,player.global_position])
		if not ok:break
	inside_test=false
	_expect(seen==expected and air_ticks==0 and longest_air==0 and max_frame_distance<.135 and player.global_position.distance_to(start)<.3 and player.is_on_floor() and not player.is_flying,"continuous tour, ordinary walking speed and grounded return")
	print("HOME_TOUR ",passes,"/",checks," doors=",seen," frames=",frames," length=",travelled," air_ticks=",air_ticks," max_tick=",max_frame_distance)
	quit(0 if passes==checks else 1)
