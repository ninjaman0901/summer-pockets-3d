extends "res://tests/verify_massif_links.gd"
## One run per direction. No teleport, no player removal, no gravity override.
func _run()->void:
	await _begin()
	label="NATURAL_FOREST"
	var obj:Dictionary=preload("res://assets/village/kamome_route_waypoints.json").data
	var k:=_positions(obj.walk_waypoints)
	var way:=_positions(obj.approach)
	var f:=_positions(map_data.trails.ForestPass)
	var fast_mode:bool="--sprint" in OS.get_cmdline_user_args()
	var arms:Array=[["first meadow",13,18,"a"],["through Y turnout and trees",25,29,"b"],["camp rear",30,35,"c"]]
	var lanes:Array=[["forest pass",_track(f,f[96],f[162])],["forest link",way]]
	_expect(player.is_on_floor() and _horizontal(player.global_position-f[96]).length()<.4,"player on forest pass at 96")
	if not fast_mode:
		var station:=0
		for arm in arms:
			lanes.append(["rail to "+arm[0],_track(k,k[station],k[arm[1]])])
			lanes.append([arm[0],_positions(obj.glades[arm[3]])])
			station=arm[2]
		lanes.append(["rail to cave mouth",_track(k,k[station],k[41])])
	else:
		lanes.append(["uninterrupted track",_track(k,k[0],k[41])])
	lanes.append_array([["underground",_track(k,k[41],k[63])],["ship entrance",_track(k,k[63],k[66])],["cabin",_track(k,k[66],k[70])],["return deck",_track(k,k[70],k[66])],["return bay",_track(k,k[66],k[63])],["return cave",_track(k,k[63],k[41])]])
	if fast_mode:
		var station:=41
		arms.reverse()
		for arm in arms:
			lanes.append(["return rail to "+arm[0],_track(k,k[station],k[arm[2]])])
			var back:=_positions(obj.glades[arm[3]])
			back.reverse()
			lanes.append(["return "+arm[0],back])
			station=arm[1]
		lanes.append(["return rail",_track(k,k[station],k[0])])
	else:
		var lee:=_positions(obj.glades.d)
		lee.reverse()
		lanes.append_array([["portal toward camp",_track(k,k[41],k[31])],["south slope",lee],["return full track",_track(k,k[26],k[0])]])
	lanes.append_array([["reverse link",_track(way,way[-1],way[0])],["return to forest",_track(f,f[162],f[96])]])
	for seg in lanes:
		var course:Array[Vector3]
		course.assign(seg[1])
		if not await _leg(seg[0],course,fast_mode,.45):
			_finish(false)
			return
	_expect(player.position.distance_to(f[96])<.51,"forest start reached without reset")
	_finish(true)
