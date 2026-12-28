extends "res://tests/verify_massif_links.gd"
## H: one live controller, no respawn, no test transform/velocity writes.
## -- --harbor=shopdoor [--sprint] [--west-first] [--same-arm] [--sidings]
## Default: LittleShop → east forest entrance → rocky approach → rail → cave mouth
##          → west forest entrance → same shop. Distances are in-world XZ, not GPS.
const STREET_H = preload("res://scripts/woodland_street.gd")
var _shop_prior := Vector3.ZERO
var _shop_m := 0.0
var _shop_3d := 0.0
var _shop_detour_m := 0.0

func _shop_tick() -> void:
	if not sample_live:
		return
	var p := player.global_position
	var delta := p - _shop_prior
	_shop_prior = p
	_shop_m += _horizontal(delta).length()
	_shop_3d += delta.length()

func _reverse_sections(items:Array) -> Array:
	var rev:Array = []
	for i in range(items.size()-1,-1,-1):
		var route:Array[Vector3] = []
		route.assign(items[i][1])
		route.reverse()
		rev.append(["return: " + str(items[i][0]),route])
	return rev

func _shop_sections(items:Array, sprint:bool) -> bool:
	for row in items:
		var route:Array[Vector3] = []
		route.assign(row[1])
		if route.is_empty() or player.position.distance_to(route[0]) > .76:
			_expect(false,"disconnected leg: " + str(row[0]) + " at " + str(player.position))
			return false
		var prior := _shop_m
		if not await _leg(row[0],route,sprint,.47):
			for i in player.get_slide_collision_count():
				var hit := player.get_slide_collision(i)
				print("CONTACT ",hit.get_collider().get_path()," at ",hit.get_position()," normal ",hit.get_normal())
			return false
		if row.size() > 2 and row[2]:
			_shop_detour_m += _shop_m - prior
		print("H_XZ ",row[0]," leg_m=",snappedf(_shop_m-prior,.001)," total_m=",snappedf(_shop_m,.001)," ticks=",ticks)
	return true

func _shop_branch(items:Array, caption:String, route:Array[Vector3]) -> void:
	if route.size()<2:
		return
	var rt:Array[Vector3] = route.duplicate()
	rt.reverse()
	items.append([caption,route,true])
	items.append(["rejoin from "+caption,rt,true])

func _run() -> void:
	await _begin()
	label = "SHOP_FOREST_PORTAL"
	var args := OS.get_cmdline_user_args()
	var sprint := "--sprint" in args
	var west_first := "--west-first" in args
	var same_arm := "--same-arm" in args
	var sidings := "--sidings" in args
	var shop := island.get_node_or_null("Landmarks/LittleShop") as Node3D
	_expect(shop != null and "--harbor=shopdoor" in args,"actual LittleShop, launched at its own glass porch")
	if checks!=passes:
		_finish(false)
		return
	var porch := shop.to_global(Vector3(6.25,.076,1.1))
	_expect(player.is_on_floor() and player.position.distance_to(porch)<.25,"spawn at LittleShop, not the fish shop or B02")
	_shop_prior = player.global_position
	physics_frame.connect(_shop_tick)
	var grade:Dictionary = preload("res://assets/village/school_grade.json").data
	var woods:Dictionary = preload("res://assets/village/woodlane.json").data
	var old_rail:Dictionary = preload("res://assets/village/kamome_route_waypoints.json").data
	ring = _positions(STREET_H.profile(map_data.ring_centerline_xyz))
	var top := _positions(grade.climb)
	var lower := _positions(grade.route)
	var f := _positions(woods.forest)
	var k := _positions(old_rail.walk_waypoints)
	var linked := _positions(old_rail.approach)
	var shed := _positions(old_rail.store_siding)
	var branch := _positions(old_rail.siding)
	var curve := _positions(old_rail.forest_curve)
	var mouth := _positions([old_rail.portal])[0]
	var toe := _nearest_index(lower,top[0])
	var start_r := _nearest_index(ring,lower[toe])
	var r_w := _nearest_index(ring,f[-1])
	var r_e := _nearest_index(ring,f[0])
	var i_hint := int(old_rail.ep05_study.get("approach_from_forestpass",162))
	var i_first := _nearest_index(k,shed[0])
	var i_y := _nearest_index(k,branch[0])
	var i_c := _nearest_index(k,curve[0])
	var i_p := _nearest_index(k,mouth)
	_expect(ring[start_r].distance_to(lower[toe])<.06 and lower[toe].distance_to(top[0])<.06,"leave at actual foot of school climb; never enter gate")
	_expect(ring[r_w].distance_to(f[-1])<.06 and ring[r_e].distance_to(f[0])<.06,"both current woodlane junctions match the ring")
	_expect(i_hint==162 and f[i_hint].distance_to(linked[0])<.06 and linked[-1].distance_to(k[0])<.06 and linked.size()>240 and i_hint!=96,"hidden turn, not MountainTrail")
	_expect(i_first>12 and i_first<i_y and i_y<i_c and i_c<i_p and k[i_p].distance_to(mouth)<.06,"walk first, then shed turnout, deep Y, last forest bend, real portal")
	if checks!=passes:
		_finish(false)
		return
	print("H_INDEX lower=",toe," ring=",start_r," west=",r_w," east=",r_e," F=",i_hint," K first/Y/bend/portal=",i_first,"/",i_y,"/",i_c,"/",i_p)
	# Go around the low rail on the open side, then take the existing lower route.
	var exit_shop:Array[Vector3] = [porch,Vector3(-475.14,3.24,-305.58),Vector3(-474.10,3.24,-306.15),Vector3(-472.48,3.22,-306.30),lower[0]]
	var trunk:Array = [
		["shop porch to lower route",exit_shop],
		["old lower route to school foot",lower.slice(0,toe+1)],
		["west ring to forest street",_track(ring,ring[start_r],ring[r_w])]]
	var via_east:Array = [
		["frontages to east entrance",_track(ring,ring[r_w],ring[r_e])],
		["east entrance to MountainTrail fork",f.slice(0,97)],
		["continue past hill fork to orange mirror",f.slice(96,151)],
		["mirror to hidden branch",f.slice(150,i_hint+1)]]
	var via_west:Array = [["western entrance to hidden branch",_track(f,f[-1],f[i_hint])]]
	var outward:Array = via_west if west_first else via_east
	var inward:Array = via_east if west_first else via_west
	if same_arm:
		inward = outward
	var bare:Array = [["leave through trail",linked],["stony uphill before any track",k.slice(0,i_first+1)]]
	var steel:Array = [["old rail to deep switch",k.slice(i_first,i_y+1)],["running line to last forest bend",k.slice(i_y,i_c+1)],["walk to actual portal",k.slice(i_c,i_p+1)]]
	var approach:Array = trunk + outward + bare
	if not await _shop_sections(approach,sprint):
		_finish(false)
		return
	print("H_FIRST_RAIL arm=",("west" if west_first else "east")," xz_m=",_shop_m," first_K=",i_first)
	var visit:Array = []
	if sidings:
		shed[-1] = Vector3(-437.45000,25.34651,297.71750)
		_shop_branch(visit,"small shed (closed door)",shed)
	visit.append(steel[0])
	if sidings:
		_shop_branch(visit,"deep Y side track",branch)
	visit.append(steel[1])
	if sidings:
		_shop_branch(visit,"forest curve, separate from the mouth",curve)
	visit.append(steel[2])
	if not await _shop_sections(visit,sprint):
		_finish(false)
		return
	var out_m := _shop_m
	_expect(player.is_on_floor() and player.position.distance_to(mouth)<.55,"reached portal on foot without mistaking bend for entry")
	print("H_PORTAL arm=",("west" if west_first else "east")," xz_m=",out_m," without_optional_legs_m=",out_m-_shop_detour_m," direct_reference_xz_m=",_distance(k.slice(0,i_p+1)))
	if not await _shop_sections(_reverse_sections(steel)+_reverse_sections(bare)+_reverse_sections(inward)+_reverse_sections(trunk),sprint):
		_finish(false)
		return
	_expect(player.position.distance_to(porch)<.55 and player.is_on_floor(),"back on the same LittleShop apron")
	_expect(below_one==0 and airborne==0 and exposed==0,"no water rejection, flight or unsupported frame")
	print("H_SHOP_LOOP out_xz_m=",out_m," back_xz_m=",_shop_m-out_m," total_xz_m=",_shop_m," full_3d_m=",_shop_3d," optional_xz_m=",_shop_detour_m," sprint=",sprint," same_arm=",same_arm)
	_finish(true)
