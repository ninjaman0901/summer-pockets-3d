extends "res://tests/verify_p1_airwater.gd"
## Landing checks are separate from the no-flight mountain walk.
const ACCESS = preload("res://scripts/mountain_access.gd")
const PROFILE = preload("res://assets/village/mountain_route.json")

func _run() -> void:
	var world:Node3D=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(world)
	await _wait(24)
	player=world.get_node("Player") as CharacterBody3D
	var surface:=world.get_node("Landmarks/MountainTrail")
	var art:=world.get_node("Landmarks/MountainGrove")
	var ignore: Array[RID]=[]
	var soil_bodies:=0
	for section:Node in [surface,art]:
		for body:StaticBody3D in section.find_children("*","StaticBody3D",true,false):
			ignore.append(body.get_rid())
			if section==surface:
				soil_bodies+=1
				_expect(body.get_collision_layer_value(1) and body.get_collision_layer_value(ACCESS.SURFACE_LAYER),"walking and hill probes share the physical surface")
	_expect(soil_bodies>0,"physical mountain soil present")
	var steps:=_positions(PROFILE.data.centerline)
	var space:=world.get_world_3d().direct_space_state
	var hidden_count:=0
	var accepted:=0
	var old_foot:=Vector3.ZERO
	var high_foot:=Vector3.ZERO
	var largest:=0.
	var reprobe:=0
	for i in range(0,steps.size(),4):
		var p:=steps[i]
		var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*55.,p-Vector3.UP*55.,1,ignore)
		var below:=space.intersect_ray(ray)
		if below.is_empty():
			continue
		var floor_point:Vector3=below["position"]
		var gap:=p.y-floor_point.y
		if gap < 2.2 or below["normal"].y<.80:
			continue
		hidden_count+=1
		if player.call("_landing_feet",floor_point+.75*Vector3.UP,3.0) != null:
			accepted+=1
		var top:Variant=player.call("_landing_feet",p+Vector3.UP,3.0)
		if top!=null and absf(top.y-p.y)<.25:
			reprobe+=1
			if gap>largest:
				old_foot=floor_point
				high_foot=p
				largest=gap
	_expect(hidden_count>20 and accepted==0,"no hidden-floor return: %d of %d accepted"%[accepted,hidden_count])
	_expect(reprobe==hidden_count,"visible mountain surface still landable: %d of %d"%[reprobe,hidden_count])
	if largest>2.2:
		# Use a real foothill landing before climbing. The shared input
		# harness moves vertically for at most 200 ticks per flight.
		var staged:=await _flight_to(steps[0]+Vector3.UP)
		_expect(staged and player.position.distance_to(steps[0])<.36,"ordinary flight exit on original ForestPass")
		var open:=await _flight_to(high_foot+Vector3.UP)
		_expect(open and player.position.distance_to(high_foot)<.36,"normal flight exit onto slope")
		var reserve:=player.position
		var safe:=await _flight_to(old_foot+Vector3.UP)
		_expect(safe and player.position.distance_to(reserve)<.42,"unsafe exit returns to last dry slope")
	print("MOUNTAIN_LANDING ",passes,"/",checks," hidden=",hidden_count," max_gap_m=",largest)
	quit(0 if checks==passes else 1)
