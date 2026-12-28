extends "res://tests/verify_round_island_walk.gd"
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(41)
	var berm:=world.get_node_or_null("Landmarks/C07JoinedBerm/Hillside") as StaticBody3D
	if not berm:
		push_error("No C07 support.")
		quit(1)
		return
	var space:=berm.get_world_3d().direct_space_state
	var points:=_positions(JSON.parse_string(FileAccess.get_file_as_string("res://proof/natural-walk/checks/site-berm-xyz.json")))
	var misses:=0
	var highest:=0.
	var min_up:=1.
	for pos in points:
		var ray:=PhysicsRayQueryParameters3D.create(pos+Vector3.UP*.34,pos-Vector3.UP*.34,1<<24)
		var mark:=space.intersect_ray(ray)
		if not mark or mark.collider!=berm:
			misses+=1
			continue
		highest=maxf(highest,absf(pos.y-mark.position.y))
		min_up=minf(min_up,mark.normal.y)
	print("HIDEOUT_CONTACT samples=%d missing=%d worst=%.6f m min_up=%.4f"%[points.size(),misses,highest,min_up])
	quit(0 if points.size()>500 and misses==0 and highest<.002 and min_up>.0 else 1)
