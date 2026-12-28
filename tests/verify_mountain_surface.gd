extends "res://tests/verify_p1_continuous_coast.gd"
## Real player, real berth, ordinary W/Shift steering. Do not relocate the player
## even between trials. Check both shoulders and summit descent at both speeds.
const ROUTE = preload("res://assets/village/mountain_route.json")
const MASK := 1 << 17
var px: Array[Vector3]
var previous: Vector3
var flight_frames := 0
var max_dy := 0.
var highest := 0.
var unsupported := 0
var successive_air := 0
var high_step := 0.
var sampling := false
var observed_frames := 0

func _watch() -> void:
	var next := player.position
	var step := next-previous
	flight_frames += int(player.get("is_flying"))
	highest=maxf(next.y,highest)
	high_step=maxf(high_step,step.length())
	max_dy=maxf(max_dy,absf(step.y))
	successive_air=0 if player.is_on_floor() else (successive_air+1)
	unsupported=maxi(unsupported,successive_air)
	observed_frames+=1
	previous=next

func _lane_point(i:int, offset:float) -> Vector3:
	# On the inside of the turn the C07 raised entry starts around i=446.
	# Centre within the through lane before the junction instead of crossing its kerb.
	var dir: Vector3=(px[mini(i+1,px.size()-1)]-px[maxi(i-1,0)])
	return px[i]+offset*lerpf(1.,.32,smoothstep(413.,437.,float(i)))*Vector3(-dir.z,0.,dir.x).normalized()

func _checks() -> void:
	var space := island.get_world_3d().direct_space_state
	var probe := PhysicsRayQueryParameters3D.new()
	probe.collision_mask=MASK
	var misses := 0
	var total := 0
	var worst_y := 0.
	var min_ny := 1.
	# First 4 metres are a feather into the old ground. Actual walking below
	# checks that transition; a MountainEarth-only ray need not hit it.
	for i in range(17,px.size()):
		for lane:float in [-1.75,-1.35,0.,1.35,1.75]:
			var p:=_lane_point(i,lane)
			probe.from=p+Vector3.UP*3.
			probe.to=p-Vector3.UP*3.
			var info:=space.intersect_ray(probe)
			total+=1
			if info.is_empty():
				misses+=1
			else:
				worst_y=maxf(worst_y,absf(info.position.y-p.y))
				min_ny=minf(min_ny,info.normal.y)
	_expect(total==(px.size()-17)*5 and total>3500 and misses==0 and worst_y<.13 and min_ny>.89,
		"mountain-only floor rays=%d missed=%d max_y_delta=%.4f min_normal_y=%.4f" % [total,misses,worst_y,min_ny])

func _hike(offset:float,sprint:bool) -> bool:
	var path:Array[Vector3]=[]
	for i in range(0,px.size(),3):
		path.append(_lane_point(i,offset))
	path.append(_lane_point(px.size()-1,offset))
	var before := travelled
	if not await _leg("ascent %.2f run=%s" % [offset,sprint],path,sprint,.15):
		return false
	_expect(absf(player.position.y-43.66)<.18 and travelled-before>184.,"summit reached from existing trail")
	path.reverse()
	if not await _leg("descent %.2f run=%s" % [offset,sprint],path,sprint,.34):
		return false
	return true

func _tour() -> bool:
	var forest:=_positions(map_data.trails.ForestPass)
	var branch:=_track(forest,forest[0],px[0])
	var to_forest:=_track(ring,JUNCTION,forest[0])
	if not await _leg("pier to ring",[Vector3(19.85,2,5),Vector3(-1.5,6.15,5),JUNCTION],true):
		return false
	if not await _leg("ring to ForestPass",to_forest,true):
		return false
	if not await _leg("ForestPass to branch",branch,true):
		return false
	sampling=true
	previous=player.position
	physics_frame.connect(_watch)
	for speed:bool in [false,true]:
		for lane:float in [0.,1.35,-1.35]:
			if not await _hike(lane,speed):
				return false
	physics_frame.disconnect(_watch)
	sampling=false
	branch.reverse()
	to_forest.reverse()
	if not await _leg("down through ForestPass",branch,true):
		return false
	if not await _leg("ring from ForestPass",to_forest,true):
		return false
	return await _leg("return to same berth",[Vector3(-1.5,6.15,5),Vector3(19.85,2,5),DOCK],true)

func _run() -> void:
	map_data=DATA.data
	ring=_positions(map_data.ring_centerline_xyz)
	px=_positions(ROUTE.data.centerline)
	island=(load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate() as Node3D
	root.add_child(island)
	await _wait(24)
	player=island.get_node("Player") as CharacterBody3D
	_expect(player.is_on_floor() and player.position.distance_to(DOCK)<.1,"ordinary berth start")
	_checks()
	var completed:=await _tour()
	if sampling:
		physics_frame.disconnect(_watch)
	_expect(completed and travelled>2890 and player.position.distance_to(DOCK)<.53,"pier to mountain and back")
	_expect(highest>43.56 and flight_frames==0 and high_step<.14 and max_dy<.075 and unsupported<=2,"continuous hiking")
	print("MOUNTAIN_SURFACE ",passes,"/",checks," total_m=",travelled," hike_ticks=",observed_frames,
		" flight=",flight_frames," long_air=",unsupported," max_step=",high_step," max_dy=",max_dy," top=",highest)
	quit(0 if checks==passes else 1)
