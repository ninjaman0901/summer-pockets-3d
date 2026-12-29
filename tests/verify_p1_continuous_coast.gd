extends "res://tests/verify_round_island_walk.gd"
## One continuous production walk, from the actual berth down connected roads.
## All legs use the normal CharacterBody capsule with W, Shift and steering;
## no test-side reposition, velocity, terrain, camera or flight changes.
const DATA = preload("res://assets/village/terrain_contract.json")
var island: Node3D
var map_data: Dictionary
var ring: Array[Vector3]
var count_legs: int = 0

func _done() -> void:
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	print("SP_P1_WALKABOUT_COAST ",passes,"/",checks," legs=",count_legs," frames=",frames,
		" total_m=",travelled," max_step=",max_frame_distance," no_ground=",longest_air)
	quit(0 if checks==passes and count_legs>=16 else 1)

func _track(path:Array[Vector3], begin:Vector3, end:Vector3) -> Array[Vector3]:
	var start_idx:=_nearest_index(path,begin)
	var end_idx:=_nearest_index(path,end)
	var course:=path.slice(mini(start_idx,end_idx),maxi(start_idx,end_idx)+1)
	if start_idx>end_idx:
		course.reverse()
	return course

func _leg(tag:String, points:Array[Vector3], fast:bool=false, ytol:float=.45) -> bool:
	count_legs+=1
	if points.is_empty():
		_expect(false,"no waypoints for "+tag)
		return false
	var dist:=travelled
	var stop:Vector3=points[-1]
	var ok:=await _go(points,fast)
	var pos:=player.position
	ok=ok and _horizontal(pos-stop).length()<.52 and absf(pos.y-stop.y)<ytol and player.is_on_floor() and not bool(player.get("is_flying"))
	_expect(ok, "%s (%.1fm) at %s expected %s" % [tag,travelled-dist,pos,stop])
	return ok

func _test_rail(tag:String, start:Vector3, stop_z_low:float, stop_z_high:float) -> bool:
	# Push north against a fixed boundary long enough to walk beyond it if absent.
	player.rotation.y=0.
	_input_key(KEY_SHIFT,false)
	_input_key(KEY_W,true)
	var worst := player.position.z
	for i in range(85):
		var before:=player.position
		await physics_frame
		frames+=1
		var delta:=player.position-before
		travelled+=_horizontal(delta).length()
		air=0 if player.is_on_floor() else air+1
		longest_air=maxi(air,longest_air)
		max_frame_distance=maxf(max_frame_distance,delta.length())
		worst=minf(worst,player.position.z)
	_input_key(KEY_W,false)
	await _wait(12)
	var ok:=worst>=stop_z_low and player.position.z<=stop_z_high and player.is_on_floor() and absf(player.position.y-start.y)<.2
	_expect(ok,"%s reached %s (min z=%.3f)"%[tag,player.position,worst])
	if not ok:
		return false
	return await _leg(tag+" back",[start])

func _headland() -> bool:
	var road:=_positions(map_data.trails.HarborRoad)
	var path:=_track(road,road[0],Vector3(103.577,2.64,52.496))
	if not await _leg("HarborRoad from ring",path,true):
		return false
	var access:Array[Vector3]=[Vector3(118,2.6,53),Vector3(125.85,2.6,58.5),Vector3(128,2.6,59),Vector3(130,2.36,58.05),Vector3(131.65,1.17,57.7)]
	if not await _leg("C01 lookout",access):
		return false
	access.reverse()
	access.append(path[-1])
	if not await _leg("C01 return to HarborRoad",access):
		return false
	path.reverse()
	return await _leg("HarborRoad leaves coast, back to ring",path,true)

func _fields() -> bool:
	var road:=_positions(map_data.trails.CountryRoad)
	var fields:=Vector3(-149.,4.8,43.)
	var turn:=Vector3(-148.927,5.37,22.595)
	if not await _leg("CountryRoad from harbour",_track(road,road[-1],turn),true):
		return false
	if not await _leg("C06 north access",[Vector3(-149.,4.8,31.),fields]):
		return false
	if not await _leg("C06 west farm lane",[Vector3(-168.,4.8,43.)]):
		return false
	if not await _leg("C06 east farm lane",[Vector3(-130.,4.8,43.)]):
		return false
	if not await _leg("C06 south farm lane",[fields,Vector3(-149.,4.8,55.)]):
		return false
	# The farmhouse at (-151,61) is solid: take the actual in-between lane.
	return await _leg("C06 lane between houses to ForestPass",[Vector3(-146.5,4.68,57.),Vector3(-146.5,4.63,66.),Vector3(-150.,4.65,69.)])

func _school() -> bool:
	var school:=island.get_node("Landmarks/B03_School") as Node3D
	var hill:=_stride(_positions(preload("res://assets/village/school_grade.json").data.climb),[])
	var road:=ring[_nearest_index(ring,hill[0])]
	if not await _leg("B03 climb from ring",hill,true) or not await _school_gate(school):return false
	for route in [["court and pool gate",[[-8.35,21.65],[-8.35,18.4],[-10.8,18.0], [-10.8, 6.1], [2.9, 3.9], [-10.8, 8.65], [-12.92, 8.65], [-14.82, 8.65], [-15.1, 11.91], [-15.38, 12.34]]],["full dry lap",[[-15.38, 12.34], [-42.92, 12.34], [-42.92, 24.5], [-15.38, 24.5], [-15.38, 12.34]]],["both gates",[[-15.1, 11.91], [-14.81, 8.65], [-12.92, 8.65], [-10.8, 8.65], [-10.8,18.0],[-8.35,18.4],[-8.35,22.6]]]]:
		var local:Array[Vector3]=[]
		for row in route[1]:local.append(school.to_global(Vector3(row[0],.16 if row[0]<-14 else .0,row[1])))
		if route[0]=="both gates":
			# The accepted pool descent places this point OUTSIDE the level court.
			# Interpolate the two existing school_grade survey stations, retaining
			# the same XZ, round-trip order and original 11 cm tolerance.
			var curve:=_positions(preload("res://assets/village/school_grade.json").data.climb)
			var exit_point:=local[-1] as Vector3
			for j in range(1,curve.size()):
				var lo:=curve[j-1]
				var hi:=curve[j]
				if hi.z<=lo.z or absf(lo.x-exit_point.x)>.05 or not(lo.z<=exit_point.z and exit_point.z<=hi.z):continue
				exit_point.y=lerpf(lo.y,hi.y,inverse_lerp(lo.z,hi.z,exit_point.z))
				local[-1]=exit_point
		if not await _leg("B03 "+route[0],local,false,.11):return false
		if route[0]=="court and pool gate":
			var side:=school.to_global(Vector3(-19.23,.16,12.19))
			if not await _leg("B03 near edge",[side],false,.11):return false
			if not await _test_rail("B03 splash guard",side,school.position.z-12.92,school.position.z-12.31):return false
	hill.reverse()
	hill.append(road)
	return await _leg("B03 down to ring",hill,true)

func _dam() -> bool:
	# Enter and leave at the old western junction. The former through-track
	# remains a dry link; the actual dam is now an optional CapeRoad spur.
	var path:=_positions(map_data.trails.ReservoirWalk)
	var cape:=_positions(map_data.trails.CapeRoad)
	var spur:=cape[249]
	var west:=_track(ring,path[0],cape[0])
	var to_spur:=_track(cape,cape[0],spur)
	_expect(west[0].distance_to(path[0])<.10 and west[-1].distance_to(cape[0])<.10 and to_spur[-1].distance_to(spur)<.10,"C02 uses shared ring and CapeRoad junctions")
	if not await _leg("west entrance to CapeRoad",west,true):return false
	if not await _leg("CapeRoad to forest spur",to_spur,true):return false
	var crest:=Vector3(-551.,6.65,-266.)
	var approach:=_positions(preload("res://assets/village/school_forest.json").data.approach).slice(1)
	if not await _leg("C02 Pond0 dam crest",approach):return false
	if not await _test_rail("C02 waterside safety rail",crest,-268.4,-267.0):return false
	var lock:=Vector3(-561.1,6.65,-266.)
	if not await _leg("C02 intake", [lock]):return false
	if not await _test_rail("C02 closed sluice guard",lock,-268.4,-267.0):return false
	if not await _leg("C02 crest west",[Vector3(-565.,6.65,-266.)]):return false
	if not await _leg("C02 crest east",[Vector3(-537.,6.65,-266.)]):return false
	var spill:Array[Vector3]=[Vector3(-537.,6.65,-266.9),Vector3(-533.1,6.725,-266.9),Vector3(-523.6,6.725,-266.9),Vector3(-522.,6.6,-266.9)]
	if not await _leg("C02 spillway both abutments",spill):return false
	spill.reverse()
	if not await _leg("C02 spillway back",spill):return false
	approach.reverse()
	approach.append(spur)
	if not await _leg("C02 back to CapeRoad",approach):return false
	to_spur.reverse()
	west.reverse()
	if not await _leg("CapeRoad back to ring",to_spur,true):return false
	if not await _leg("return to western junction",west,true):return false
	var old_turn:=Vector3(-202.734,5.9713,-88.369)
	if not await _leg("retained path to old turn",_track(path,path[0],old_turn),true):return false
	if not await _leg("retained path to ValleyRoad",_track(path,old_turn,path[-1]),true):return false
	var valley:=_positions(map_data.trails.ValleyNorth)
	return await _leg("ValleyRoad to north ring",_track(valley,path[-1],valley[-1]),true)

func _beach() -> bool:
	var road:=_positions(map_data.trails.BeachRoad)
	var shore:=_positions(map_data.trails.BeachWalk)
	var counter:Array[Vector3]=[Vector3(-83,1.4,-222),Vector3(-90,1.62,-225.9),
		Vector3(-103,2.18,-227.2),Vector3(-108,2.35,-225.01),Vector3(-108,2.35,-221.72)]
	var breakwater:Array[Vector3]=[Vector3(-90,1.62,-225.9),Vector3(-80,1.41,-227.1),
		Vector3(-75,1.45,-229),Vector3(-75,1.45,-231.1),Vector3(-75,1.49,-236),
		Vector3(-75,1.49,-242),Vector3(-75,1.49,-248),Vector3(-75,1.49,-252.34)]
	if not await _leg("west ring to beach",_track(ring,player.position,road[-1]),true):
		return false
	if not await _leg("west approach of BeachRoad",_track(road,road[-1],shore[0]),true):
		return false
	if not await _leg("BeachWalk",shore):
		return false
	if not await _leg("C03 canopy",counter,false,.11):
		return false
	if not await _leg("C03 exit",[counter[3],counter[2]]):
		return false
	if not await _leg("C04 breakwater",breakwater,true,.11):
		return false
	if not await _test_rail("C04 cable",breakwater[-1],-253.2,-252.4):
		return false
	breakwater.reverse()
	if not await _leg("C04 shore",[breakwater[1],breakwater[2],breakwater[3],breakwater[4],breakwater[5],Vector3(-79,1.48,-224)]):
		return false
	shore.reverse()
	if not await _leg("back to BeachRoad",shore,true):
		return false
	if not await _leg("east approach of BeachRoad",_track(road,shore[-1],road[0]),true):
		return false
	return true

func _circuit() -> bool:
	var harbor:=_positions(map_data.trails.HarborRoad)
	var forest:=_positions(map_data.trails.ForestPass)
	var res:=_positions(map_data.trails.ReservoirWalk)
	var valley:=_positions(map_data.trails.ValleyNorth)
	if not await _leg("pier to upper junction",[Vector3(19.85,2,5),Vector3(-1.5,6.15,5),JUNCTION]):
		return false
	if not await _leg("first south bend",_track(ring,JUNCTION,harbor[0])):
		return false
	if not await _headland():
		return false
	if not await _fields():
		return false
	if not await _leg("ForestPass end to end from ring",forest,false):
		return false
	var gate_road:=_stride(_positions(preload("res://assets/village/school_grade.json").data.climb),[])[0]
	if not await _leg("ring east to B03 approach",_track(ring,forest[-1],gate_road)):
		return false
	if not await _school():
		return false
	if not await _leg("ring west to ReservoirWalk",_track(ring,player.position,res[0]),true):
		return false
	if not await _dam():
		return false
	if not await _beach():
		return false
	var first:=_nearest_index(ring,player.position)
	if not await _leg("north ring to junction",ring.slice(first),true):
		return false
	return await _leg("upper junction back to pier",[Vector3(-1.5,6.15,5.),Vector3(19.85,2,5),DOCK])

func _run() -> void:
	map_data=DATA.data
	ring=_positions(map_data.ring_centerline_xyz)
	var main: String=ProjectSettings.get_setting("application/run/main_scene")
	island=(load(main) as PackedScene).instantiate() as Node3D
	root.add_child(island)
	await _wait(24)
	player=island.get_node("Player") as CharacterBody3D
	var cam:=player.get_node("LookPivot/Camera3D") as Camera3D
	_expect(cam==root.get_camera_3d() and is_equal_approx(cam.fov,65.) and is_equal_approx(cam.global_position.y-player.position.y,1.65) and player.position.distance_to(DOCK)<.1 and player.is_on_floor(),"normal launch")
	for id in ["C01_Headland","C02_Dam","B03_School","C06_Fields","C03_Seahouse","C04_Breakwater"]:
		var place:=island.get_node_or_null("Landmarks/"+id) as Node3D
		_expect(place!=null and place.is_visible_in_tree() and not place.find_children("*", "MeshInstance3D",true,false).is_empty(),"live district "+id)
	var ok:=await _circuit()
	_expect(ok and travelled>1200 and player.position.distance_to(DOCK)<.52 and not bool(player.get("is_flying")),"single input-driven circuit")
	_expect(max_frame_distance<.23 and longest_air<13,"no unexpected fall, position reset, or jump")
	_done()
