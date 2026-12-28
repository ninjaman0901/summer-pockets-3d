extends "res://tests/verify_round_island_walk.gd"
## Independent standing test with the actual controller. Does NOT establish
## that a pedestrian can travel from the origin to every one of these spots.
func _run()->void:
	var world=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(35)
	player=world.get_node("Player")
	var data:Array=JSON.parse_string(FileAccess.get_file_as_string("res://proof/natural-walk/checks/live-lots.json")).locations
	var underwater:bool=player.get("_inland").submerged(Vector3(-190.4,1.80,-136.4))
	if not underwater:
		print("FAIL underwater floor should be rejected")
		quit(1)
		return
	print("WATER_CONTROL reservoir bed rejected, recording its dam viewpoint")
	var readings:Array=[]
	var fails:=0
	var attempts:=0
	var moves:=0
	for row:Dictionary in data:
		var success:=false
		var record:Dictionary={"id":row.id,"tries":[]}
		for entry:Dictionary in row.fronts:
			if absf(float(entry.s))>.001 or not entry.get("free",false):continue
			var ground:=Vector3(entry.pt[0],entry.pt[1],entry.pt[2])
			player.global_position=ground+Vector3.UP*.141
			player.velocity=Vector3.ZERO
			await _wait(24)
			var landing:Vector3=player.global_position
			var wet:bool=player.get("_inland").submerged(landing) or landing.y<-.01
			var delta:float=_horizontal(landing-ground).length()
			var gap:float=landing.y-ground.y
			var ok:bool=player.is_on_floor() and not player.is_flying and not wet and delta<.175 and absf(gap)<.17
			var check:Dictionary={"pt":entry.pt,"ahead":entry.u,"body":[landing.x,landing.y,landing.z],"horizontal":delta,"dy":gap,"standing":player.is_on_floor(),"wet":wet,"ok":ok}
			record.tries.append(check)
			attempts+=1
			if ok:
				success=true
				break
		record.success=success
		if not success:
			fails+=1
			print("LOCATION_UNCLEAR ",row.id," ",record.tries)
		elif record.tries.size()>1:
			moves+=1
			print("LOCATION_ALTERNATIVE ",row.id," ",record.tries.size()," tries; stable at ",record.tries[-1].ahead)
		readings.append(record)
	var out:=FileAccess.open("res://proof/natural-walk/checks/actual-landings.json",FileAccess.WRITE)
	out.store_string(JSON.stringify(readings));out.close()
	print("FRONT_LANDINGS ",data.size()-fails,"/",data.size()," evaluated=",attempts," found_further=",moves)
	quit(0 if fails==0 else 1)
