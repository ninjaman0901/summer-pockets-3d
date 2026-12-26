extends "res://tests/verify_round_island_walk.gd"
## Use the actual shipping main scene, real CharacterBody3D and normal W / SHIFT.
## A heading is the only property written on the player. Never move the camera
## to count a pass, never assign a position, bypass collisions or toggle flight.
var lift_off:int = 0
var jump_over:bool = false
var min_height: float = INF
var trace:FileAccess
var last_trace:Vector3 = Vector3.INF
var phase: String = ""
var max_yerr:float = 0.
var anchor_count:int = 0
var prior: Vector3
var sampling := false

func _sample() -> void:
	if not sampling: return
	var p:Vector3 = player.global_position
	var dist := p.distance_to(prior)
	if frames and dist>.17:
		jump_over=true
		if dist>max_frame_distance:
			print("DISCONTINUITY ",phase, " ",prior," -> ",p)
	max_frame_distance = maxf(max_frame_distance, dist)
	frames+=1
	travelled+=_horizontal(prior-p).length()
	min_height=minf(min_height,p.y)
	if player.is_flying: lift_off+=1
	if not player.is_on_floor(): air+=1
	else: air=0
	longest_air=maxi(longest_air,air)
	if trace and (last_trace==Vector3.INF or _horizontal(p-last_trace).length()>.52):
		trace.store_line("%s,%d,%.4f,%.4f,%.4f,%d" % [phase,frames,p.x,p.y,p.z,int(player.is_on_floor())])
		last_trace=p
	prior=p

func _drive_point(target:Vector3,reach:float=.235) -> bool:
	var best:float=INF
	var stalled:int=0
	for tick in range(1800):
		var delta:=_horizontal(target-player.global_position)
		if delta.length()<=reach:
			anchor_count+=1
			var err:float=absf(target.y-player.global_position.y)
			max_yerr=maxf(max_yerr,err)
			if err>.55:
				print("ALTITUDE MISS ",phase," ",target," actual=",player.global_position)
				return false
			return true
		if delta.length()<best-.04:
			best=delta.length()
			stalled=0
		else:
			stalled+=1
		if stalled>68: break
		player.rotation.y=atan2(-delta.x,-delta.y)
		await physics_frame
	print("ROUTE BLOCKED ",phase," aiming ",target," actual=",player.global_position)
	for k in range(player.get_slide_collision_count()):
		var hit:=player.get_slide_collision(k)
		print("  CONTACT ",hit.get_collider().get_path()," at ",hit.get_position()," n=",hit.get_normal())
	return false

func _leg(name:String, points:Array[Vector3],fast:bool=false) -> bool:
	var before:=travelled
	phase=name
	var y0:float=player.global_position.y
	var ok:=await _go(points,fast)
	var end:Vector3=player.global_position
	var feet:=end.distance_to(points[-1])
	ok=ok and feet<.51 and player.is_on_floor() and not player.is_flying
	_expect(ok,"%s: horizontal %.2f m; height %.2f -> %.2f; target error %.2f; position %s" % [name,travelled-before,y0,end.y,feet,str(end)])
	if not ok:_finish()
	return ok

func _back(points:Array[Vector3]) -> Array[Vector3]:
	var tmp:=points.duplicate()
	tmp.reverse()
	return tmp

func _finish() -> void:
	sampling=false
	if trace:trace.close()
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	_expect(lift_off==0 and not jump_over and max_frame_distance<.17,"flight and position discontinuity check")
	_expect(longest_air<=4 and min_height>=-.015,"ground support and dry minimum")
	print("VILLAGE_QA ",passes,"/",checks," steps=",frames," horizontal_m=",travelled, " largest_frame_m=",max_frame_distance," max_air=",longest_air, " flight_frames=",lift_off, " min_y=",min_height," waypoints=",anchor_count," max_waypoint_y_error=",max_yerr)
	quit(0 if checks==passes else 1)

func _pressure(center:Vector3,run:bool) -> bool:
	# Push into the rail ~9 m worth of input. Retaining cap ends around z=-341.
	# Do not treat "fall then controller reset" as equivalent to an intact barrier.
	phase="quay_edge"
	var on_land:=true
	var touch:=false
	player.rotation.y=0.0
	_input_key(KEY_SHIFT,run)
	_input_key(KEY_W,true)
	for i in range(150):
		await physics_frame
		if player.global_position.z< -341.02 or player.global_position.y<1.05:
			on_land=false
		if player.is_on_wall():touch=true
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(14)
	var dz:=center.z-player.global_position.z
	var ok:bool=touch and on_land and player.is_on_floor() and not player.is_flying and dz>.66 and dz<2.25 and absf(player.global_position.x-center.x)<.55
	_expect(ok,"cable guard blocks %s at x %.1f; advance %.2f, wall=%s, feet=%s" % ["sprint" if run else "walk",center.x,dz,str(touch),str(player.global_position)])
	if not ok:
		_finish()
		return false
	return await _leg("return_from_guard",[center])

func _run() -> void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	_expect(player.global_position.distance_to(DOCK)<.10 and player.is_on_floor() and not player.is_flying,"ordinary passenger landing")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			var file:=arg.trim_prefix("--trace=")
			if file.is_absolute_path() and file.ends_with(".csv") and not FileAccess.file_exists(file):
				trace=FileAccess.open(file,FileAccess.WRITE)
				if trace:trace.store_line("leg,frame,x,y,z,ground")
	prior=player.global_position
	sampling=true
	physics_frame.connect(_sample)
	var cfg:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(TERRAIN_CONTRACT))
	var ring:=_positions(cfg.ring_centerline_xyz)
	var port:Array[Vector3]=[DOCK,Vector3(19.85,2,5),Vector3(-1.5,6.15,5)]
	port.append_array(_positions(cfg.port_connector_xyz))
	if not await _leg("pier_stairs",port,true):return
	var cape:=_positions(cfg.trails.CapeRoad)
	var entry:=_back(ring)
	entry=entry.slice(0,_nearest_index(entry,cape[0])+1)
	if not await _leg("ring_to_cape",_stride(entry,[]),true):return
	var new_route:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/village/lane_walk.json"))
	var approach:=_positions(new_route.routes.west)
	var east:=_positions(new_route.routes.east)
	var entry_cape:=_nearest_index(cape,approach[0])
	var end_cape:=_nearest_index(cape,east[-1])
	var branch:=_stride(cape.slice(0,entry_cape+1),[])
	if not await _leg("cape_to_west_entrance",branch,true):return
	if not await _leg("west_climb",_stride(approach,[])):return
	var lane:Array[Vector3]=[Vector3(-604,21.6,-274),Vector3(-595,21.6,-274),Vector3(-583,21.6,-274),Vector3(-570,21.6,-274),Vector3(-562,21.6,-274)]
	# End past the stone gate, before its planter. The route JSON describes the paved
	# extent, which also supports the terminal sill and the waterfront return rails.
	var alley:Array[Vector3]=[lane[-1],Vector3(-562,21.6,-269),Vector3(-562,22.71,-264),Vector3(-562,23.6,-260),Vector3(-562,23.6,-258.4)]
	var after:Array[Vector3]=[lane[-1],Vector3(-554,21.6,-274),Vector3(-545,21.6,-274),Vector3(-532,21.6,-274)]
	var sparse:Array[Vector3]=[after[-1],Vector3(-519,21.6,-274),Vector3(-506,21.6,-274),Vector3(-496,21.6,-274)]
	if not await _leg("upper_lane_overlook_to_mirror",lane):return
	if not await _leg("right_alley_torii",alley):return
	if not await _leg("return_from_torii",_back(alley)):return
	if not await _leg("return_to_upper_start",_back(lane),true):return
	var no_turn:=lane.duplicate()
	no_turn.append_array(after.slice(1))
	if not await _leg("straight_past_alley_to_downhill_junction",no_turn):return
	if not await _leg("sparse_further_straight",sparse):return
	if not await _leg("sparse_return",_back(sparse)):return
	# Test not merely an angle label: sample the actual authored directions.
	var slope:=_positions(new_route.routes.down)
	var incoming:=_horizontal(after[-1]-after[-2]).normalized()
	var down_dir:=_horizontal(slope[mini(4,slope.size()-1)]-slope[0]).normalized()
	var up_dir:=_horizontal(alley[1]-alley[0]).normalized()
	var straight_dir:=_horizontal(sparse[-1]-sparse[0]).normalized()
	var bend_dir:=_horizontal(slope[-1]-slope[slope.size()-4]).normalized()
	_expect(incoming.cross(down_dir)<-.90 and incoming.cross(up_dir)>.90 and incoming.dot(straight_dir)>.99,"X/Z heading: right alley, left descent, through lane continues straight")
	_expect(down_dir.cross(bend_dir)>.65,"slope bends right into shore")
	_expect(slope[0].y-slope[-1].y>16.0,"physical descent exceeds 16 m")
	if not await _leg("return_to_approach",_back(after)):return
	var continuous_down:=after.duplicate()
	continuous_down.append_array(slope.slice(1))
	if not await _leg("walk_past_mirror_left_and_down",continuous_down):return
	var quay_w:Array[Vector3]=[slope[-1],Vector3(-527,1.45,-338.8),Vector3(-551,1.45,-338.8),Vector3(-573,1.45,-338.8),Vector3(-587,1.45,-338.8)]
	var quay_e:Array[Vector3]=[slope[-1],Vector3(-504,1.45,-338.8),Vector3(-495,1.45,-338.8)]
	if not await _leg("walk_quay_west",quay_w.slice(0,2)):return
	if not await _pressure(quay_w[1],false):return
	if not await _leg("quay_west_to_lamp",quay_w.slice(1,3)):return
	if not await _pressure(quay_w[2],true):return
	if not await _leg("quay_west_end",quay_w.slice(2)):return
	if not await _leg("turn_east_return",_back(quay_w),true):return
	if not await _leg("walk_quay_east",quay_e):return
	if not await _leg("return_to_slope_foot",_back(quay_e)):return
	var gap:Vector3=Vector3(-516.35,1.45,-338.8)
	if not await _leg("walk_to_cable_gap",[gap]):return
	if not await _pressure(gap,true):return
	if not await _leg("back_to_slope_foot",[slope[-1]]):return
	if not await _pressure(slope[-1],false):return
	if not await _leg("walk_back_up",_back(slope)):return
	if not await _leg("run_back_to_approach",_back(after),true):return
	if not await _leg("run_past_mirror_left_and_down",continuous_down,true):return
	if not await _leg("run_back_up",_back(slope),true):return
	if not await _leg("past_turn_to_east_link",sparse):return
	if not await _leg("east_descent",_stride(east,[])):return
	if not await _leg("east_return_climb",_back(_stride(east,[])),true):return
	if not await _leg("back_through_ridge",_back(_positions(new_route.routes.ridge)),true):return
	if not await _leg("west_return_descent",_back(_stride(approach,[]))):return
	var old_underpass:=_stride(cape.slice(end_cape,entry_cape+1),[])
	if not await _leg("cape_road_underpass",_back(old_underpass),true):return
	var out_cape:=_stride(cape.slice(0,end_cape+1),[])
	if not await _leg("return_to_ring",_back(out_cape),true):return
	if not await _leg("ring_to_village",_back(_stride(entry,[])),true):return
	if not await _leg("return_to_ferry",_back(port),true):return
	_expect(player.global_position.distance_to(DOCK)<.28,"back at normal spawn")

	_finish()
