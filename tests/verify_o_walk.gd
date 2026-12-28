extends "res://tests/verify_shop_fork.gd"
## O: actual first-person controller. One spawn only; _shop_sections routes
## the original W/Shift inputs and fails on a disconnected leg or a blocked step.
## -- --harbor=shopdoor [--sprint] [--east-first] [--out-and-back]
## -- --harbor=schoolwalk [--sprint] tests the retained northern connection.
const O_GUIDE = preload("res://assets/village/o_lanes.json")
const O_STREETS = preload("res://assets/village/lane_walk.json")
const O_NORTH = preload("res://assets/village/coast_walk.json")

func _o_rev(path:Array[Vector3])->Array[Vector3]:
	var route:Array[Vector3]=path.duplicate()
	route.reverse()
	return route

func _o_coast(key:String)->Array[Vector3]:
	for strip in O_NORTH.data.loop:
		if strip.key==key:return _positions(strip.points)
	return []

func _o_old_shore()->Array:
	var slope:=_positions(preload("res://assets/village/school_grade.json").data.route)
	var join:=_positions(O_GUIDE.data.north_join)
	var pier:=_o_coast("wharf")
	var west:=_o_coast("homecoast")
	var east:=_o_coast("shopcut")
	var here:=_nearest_index(join,slope[0])
	var school:=_nearest_index(slope,join[-1])
	var cap:=_nearest_index(slope,Vector3(-424.76,4.16,-241.357))
	_expect(player.is_on_floor() and player.position.distance_to(slope[0])<.28,"north: real lower school trailhead")
	_expect(join[here].distance_to(slope[0])<.21 and join[-1].distance_to(slope[school])<.25,"evacuated plot joined to original school elbow")
	_expect(pier[0].distance_to(west[-1])<.12 and pier[-1].distance_to(east[0])<.12,"same two coast legs on either side of the returned quay")
	var rows:Array=[["previous school foot to new north landing",_o_rev(join.slice(0,here+1))]]
	_shop_branch(rows,"retained northeast turn",east.slice(0,47))
	rows.append(["new north wall along original frontage",_o_rev(pier)])
	_shop_branch(rows,"retained northwest corner",_o_rev(west.slice(west.size()-52)))
	rows.append(["return along new north wall",pier])
	rows.append(["meadow to school shortcut",join])
	rows.append(["old school elbow to old CapeRoad",slope.slice(school,cap+6)])
	rows.append(["CapeRoad back to lower school path",_o_rev(slope.slice(0,cap+6))])
	return rows

func _o_village()->Array:
	var shop_node:=island.get_node("Landmarks/LittleShop") as Node3D
	var grade_node:=island.get_node("Landmarks/LaneUpper") as Node3D
	var options:=OS.get_cmdline_user_args()
	var gate_start:=shop_node.to_global(Vector3(6.25,.076,1.10))
	var door:=_positions(O_GUIDE.data.porch)
	var cut:=_positions(O_GUIDE.data.shortcut)
	var foreshore:=_positions(O_GUIDE.data.toe_to_shop)
	var streets:Dictionary=O_STREETS.data.routes
	var west:=_positions(streets.west)
	var upper:=_positions(streets.ridge)
	var east:=_positions(streets.east)
	var chute:=_positions(streets.down)
	var quay:=_positions(streets.waterfront)
	var court:Array[Vector3]=[]
	for local in [Vector3(-562.,21.6,-274.),Vector3(-562.,21.6,-269.),Vector3(-562.18,22.15,-266.47),Vector3(-564.55,22.4,-265.42),Vector3(-564.65,22.62,-264.35),Vector3(-564.5,23.15,-262.),Vector3(-564.62,23.505,-260.35),Vector3(-567.,23.355,-260.5),Vector3(-568.254,22.928,-261.56)]:
		court.append(grade_node.to_global(local))
	var entry:=_o_coast("headland")
	var coast_inner:=_positions(map_data.lighthouse_spur_xyz)
	var s_pick:=_nearest_index(coast_inner,cut[-1])
	var hi:=_nearest_index(upper,chute[0])
	var alley:=_nearest_index(upper,court[0])
	var sea:=_nearest_index(quay,chute[-1])
	_expect("--harbor=shopdoor" in options and player.is_on_floor() and player.position.distance_to(gate_start)<.25,"real shop porch on the relocated coast")
	_expect(door[0].distance_to(gate_start)<.035 and door[-1].distance_to(cut[0])<.08,"shop and low railing on the same transformed plot")
	_expect(chute[0].distance_to(upper[hi])<.035 and chute[-1].distance_to(quay[sea])<.04,"complete slope joins both upper and waterfront streets")
	_expect(upper[alley].distance_to(court[0])<.04 and court[4].distance_to(Vector3(50.46863,22.64,156.01914))<.045,"white gate belongs to this side court")
	_expect(entry[27].distance_to(west[0])<.08 and coast_inner[s_pick].distance_to(cut[-1])<.07,"west headland and lighthouse-spur junctions both real")
	var rows:Array=[["apron around low rail to foot of chute",_o_rev(foreshore)]]
	_shop_branch(rows,"new waterfront and last cottage",_o_rev(quay.slice(0,sea+1)))
	rows.append(["walk up the full downhill lane",_o_rev(chute)])
	rows.append(["ridge to alley mouth",_o_rev(upper.slice(alley,hi+1))])
	_shop_branch(rows,"white torii side court only",court)
	rows.append(["ridge to the grassy headland side",_o_rev(upper.slice(0,alley+1))])
	rows.append(["down the new west toe, clear of C01 rope",_o_rev(west)])
	_shop_branch(rows,"original C01 approach",_o_rev(entry.slice(15,28)))
	rows.append(["back up the west toe",west])
	rows.append(["through street does not pass through gate",upper])
	var toe:Array[Vector3]=east.duplicate()
	toe.append(cut[-1])
	rows.append(["east toe to original lighthouse trail",toe])
	_shop_branch(rows,"lighthouse trail on the original ground",_o_rev(coast_inner.slice(s_pick-23,s_pick+1)))
	rows.append(["east shoulder to relocated shop branch",_o_rev(cut)])
	rows.append(["back to same entrance around fixed rail",_o_rev(door)])
	return rows

func _run()->void:
	await _begin()
	var opts:=OS.get_cmdline_user_args()
	var north:bool="--harbor=schoolwalk" in opts
	var sprint:bool="--sprint" in opts
	label="O_NORTH_RETURN" if north else "O_VILLAGE_LOOP"
	var actual:=player.global_position
	_shop_prior=actual
	physics_frame.connect(_shop_tick)
	var steps:Array=_o_old_shore() if north else _o_village()
	if checks!=passes:
		_finish(false)
		return
	if not north and "--east-first" in opts:
		steps=_reverse_sections(steps)
	if not await _shop_sections(steps,sprint):
		_finish(false)
		return
	if "--out-and-back" in opts:
		if not await _shop_sections(_reverse_sections(steps),sprint):
			_finish(false)
			return
	_expect(player.position.distance_to(actual)<.57 and player.is_on_floor(),"finished back at the only spawn")
	_expect(airborne==0 and exposed==0 and below_one==0,"no unsupported, flight or wet frame")
	print("O_WALK label=",label," xz_m=",_shop_m," spatial_m=",_shop_3d," ticks=",ticks," sprint=",sprint," east_first=",("--east-first" in opts))
	_finish(true)
