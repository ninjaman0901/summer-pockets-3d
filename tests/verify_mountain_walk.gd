extends "res://tests/verify_outer_walk.gd"
## Actual normal port departure. No teleports, no velocity injection and no
## flight. The standard capsule is only steered with yaw, W and Shift.
const PROFILE = preload("res://assets/village/mountain_route.json")
var climb_gain := 0.0
var crown_height := 0.0
var forest_gain := 0.0
var high_point := -INF

func _sample() -> void:
	super._sample()
	high_point = maxf(high_point,player.global_position.y)

func _mountain_tour() -> bool:
	var forest:=_positions(map_data.trails.ForestPass)
	var climb:=_positions(PROFILE.data.centerline)
	if not await _pass("port to upper junction",[Vector3(19.85,2,5),Vector3(-1.5,6.15,5),JUNCTION]):
		return false
	if not await _pass("ring to ForestPass",_track(ring,JUNCTION,forest[0]),true):
		return false
	var low:=player.position.y
	if not await _pass("ForestPass to the new uphill fork",_track(forest,forest[0],climb[0])):
		return false
	var junction:=player.position.y
	var start:=0
	for step: Array in [["from the foot to wooded terrace",28.0],["first rock bank",72.0],
			["first switchback",112.0],["upper traverse and switchback",154.0],["wild meadow edge",164.0],["low stone niche",INF]]:
		var end:=start
		while end+1 < climb.size() and PROFILE.data.stations_m[end] < step[1]:
			end+=1
		if not await _pass(step[0],climb.slice(start,end+1),false,.19):
			return false
		start=end
	crown_height = player.position.y
	climb_gain = crown_height - junction
	forest_gain = crown_height - low
	if not await _pass("down both hairpins",_reverse(climb),true,.21):
		return false
	if not await _pass("other half of existing ForestPass",_track(forest,climb[0],forest[-1]),true):
		return false
	if not await _pass("return via school road",_track(ring,forest[-1],JUNCTION),true):
		return false
	return await _pass("ordinary return to pier",[Vector3(-1.5,6.15,5),Vector3(19.85,2,5),DOCK])

func _run() -> void:
	map_data=DATA.data
	ring=_positions(map_data.ring_centerline_xyz)
	island=(load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate() as Node3D
	root.add_child(island)
	await _wait(25)
	player=island.get_node("Player") as CharacterBody3D
	var cam:=root.get_camera_3d()
	_expect(player.is_on_floor() and player.position.distance_to(DOCK)<.02 and cam.global_position.distance_to(Vector3(40,3.650624,5))<.01 and -cam.global_basis.z.dot(Vector3.LEFT)>.999 and is_equal_approx(cam.fov,65.),"standard port and camera")
	for id in ["MountainTrail","MountainGrove"]:
		var site:=island.get_node_or_null("Landmarks/"+id) as Node3D
		_expect(site!=null and site.is_visible_in_tree() and not site.find_children("*","MeshInstance3D",true,false).is_empty(),"visible meshes in "+id)
	last=player.global_position
	physics_frame.connect(_sample)
	var ok:=await _mountain_tour()
	physics_frame.disconnect(_sample)
	_expect(ok and path_m>1000 and player.position.distance_to(DOCK)<.44,"finished on the original pier")
	_expect(absf(crown_height-43.66)<.15 and climb_gain>29.0 and forest_gain>38.,"real crest height and uninterrupted ascent")
	_expect(fly==0 and min_height>.12 and biggest<.235 and air_max<=8,"no flight, major discontinuity, water or reset")
	print("MOUNTAIN_TOUR ",passes,"/",checks," legs=",count_legs," ticks=",ticks," horizontal_m=",path_m,
		" gain_from_ring=",forest_gain," gain_from_trailhead=",climb_gain," summit=",crown_height,
		" flight=",fly," longest_air=",air_max," max_step=",biggest," max_dy=",grade_step," max_y=",high_point)
	quit(0 if checks==passes else 1)
