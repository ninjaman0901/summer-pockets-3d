extends "res://tests/verify_lane_walk.gd"
## Run with --harbor=shopwalk. Only turn and apply real W / Shift inputs.
## A single player crosses the old end seam, reaches the new forecourt without taking
## the upper fork, then explores the branch and runs back to the old quay.
func _run() -> void:
	var world:Node = load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(28)
	player=world.get_node("Player")
	_expect(player.position.distance_to(world.QUAY_STARTS.shopwalk[0])<.16 and player.is_on_floor(),"start on previous seawall")
	if checks!=passes:
		_finish()
		return
	for name_id in ["ShopGround","ShopRoute","LittleShop"]:
		var district:Node=world.get_node("Landmarks/"+name_id)
		_expect(district.find_children("*","CollisionShape3D",true,false).size()>0,"native collision "+name_id)
	var glass:=Vector3(-476.986,3.74,-303.188)
	var to_verge:=Vector3(0.,0.,-1.)
	var q:=PhysicsRayQueryParameters3D.create(glass+to_verge*.53,glass+to_verge*7.8)
	q.exclude=[player.get_rid()]
	var first:Dictionary=player.get_world_3d().direct_space_state.intersect_ray(q)
	var rail:=Vector3(-476.986,3.74,-307.39)
	_expect(not first.is_empty() and rail.distance_to(first.position)<.19,"glass door ray hits the front low rail, not a house")
	prior=player.global_position
	sampling=true
	physics_frame.connect(_sample)
	var lines:Dictionary=preload("res://assets/village/shop_route.json").data.routes
	var coast:=_positions(lines.entry)
	var fork:=_positions(lines.ramp)
	var split:=_nearest_index(coast,fork[-1])
	var route:=coast.slice(0,split+1)
	if not await _leg("old quay to lower lane via red shed",route):return
	# The main opening is around the upstream end of the low rail. Do not
	# train the regression to phase through the fence or abandon the quay.
	var apron:Array[Vector3]=[Vector3(-471.73,3.24,-309.85),Vector3(-473.29,3.24,-307.26),Vector3(-474.10,3.24,-306.15),Vector3(-475.14,3.24,-305.58)]
	if not await _leg("angled lower road to the transverse shop apron",apron):return
	var canopy:Array[Vector3]=[Vector3(-477.15,3.24,-304.11)]
	if not await _leg("under the shop beam",canopy):return
	var patio:Array[Vector3]=[Vector3(-478.44,3.24,-305.98),Vector3(-478.66,3.24,-308.50)]
	if not await _leg("cross the open court toward the separate oblique ivy door",patio):return
	if not await _leg("return to the court",_back(patio)):return
	var edge:=Vector3(-479.97,3.24,-305.74)
	var gap:Array[Vector3]=[edge,Vector3(-480.94,3.24,-305.68),Vector3(-480.94,3.24,-303.02),Vector3(-481.04,3.24,-299.45)]
	if not await _leg("real tapering gap between the two separate footprints",gap):return
	if not await _leg("return through the gap",_back(gap)):return
	if not await _leg("return away from the open court around the rail",_back(apron)):return
	if not await _leg("walk over the public curve toward the existing veranda",[Vector3(-472.41,3.24,-307.06),Vector3(-468.40,3.245,-306.91)]):return
	if not await _leg("back from the veranda",[Vector3(-471.20,3.24,-307.03)]):return
	var more:=coast.slice(split+1,coast.size()-1)
	if not await _leg("opposite balcony and bend",more):return
	if not await _leg("return from bend",_back(more)):return
	var rise:=_back(fork.slice(1))
	if not await _leg("optional fork climb",rise):return
	if not await _leg("descend to common junction",_back(rise)):return
	if not await _leg("return along lower road",_back(route),true):return
	if not await _leg("back at old quay",[world.QUAY_STARTS.shopwalk[0]]):return
	_finish()
