extends "res://tests/verify_round_island_walk.gd"
## Independent standing test. The historical full survey includes pre-O lots.
## --reservoir-only isolates all three C02 fixtures; it is NOT a village pass.
const DAM_FRONTS:=["C.1","C.4","C02"]
const DAM_SHIFT:=Vector3(-350.,0.,-156.)
func _run()->void:
	var world=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(35)
	player=world.get_node("Player")
	var scope_only:bool="--reservoir-only" in OS.get_cmdline_user_args()
	var data:Array=JSON.parse_string(FileAccess.get_file_as_string("res://proof/natural-walk/checks/live-lots.json")).locations
	var old_bed:=Vector3(-190.4,1.80,-136.4)
	var underwater:bool=player.get("_inland").submerged(old_bed+DAM_SHIFT)
	var stale:bool=player.get("_inland").submerged(old_bed)
	if not underwater or stale:
		print("FAIL new underwater floor must be rejected and former bed released")
		quit(1)
		return
	print("WATER_CONTROL new bed rejected and old mask removed, recording dam viewpoints")
	var readings:Array=[]
	var fails:=0
	var attempts:=0
	var moves:=0
	var checked:Dictionary={}
	for row:Dictionary in data:
		if scope_only and row.id not in DAM_FRONTS:continue
		var success:=false
		var record:Dictionary={"id":row.id,"tries":[]}
		if row.id in DAM_FRONTS:checked[row.id]=true
		for entry:Dictionary in row.fronts:
			if absf(float(entry.s))>.001 or not entry.get("free",false):continue
			var ground:=Vector3(entry.pt[0],entry.pt[1],entry.pt[2])
			# Transform only the old C.1 dam landing, C.4 waterside view and
			# C02 shelter front. Leave any future live re-survey in place.
			if row.id in DAM_FRONTS and _horizontal(ground-Vector3(-201.,6.65,-106.)).length()<18.:
				ground+=DAM_SHIFT
			player.global_position=ground+Vector3.UP*.141
			player.velocity=Vector3.ZERO
			await _wait(24)
			var landing:Vector3=player.global_position
			var wet:bool=player.get("_inland").submerged(landing) or landing.y<-.01
			var delta:float=_horizontal(landing-ground).length()
			var gap:float=landing.y-ground.y
			var ok:bool=player.is_on_floor() and not player.is_flying and not wet and delta<.175 and absf(gap)<.17
			if row.id in DAM_FRONTS:
				ok=ok and _horizontal(landing-Vector3(-551.,6.65,-262.)).length()<18.
			var check:Dictionary={"pt":[ground.x,ground.y,ground.z],"ahead":entry.u,"body":[landing.x,landing.y,landing.z],"horizontal":delta,"dy":gap,"standing":player.is_on_floor(),"wet":wet,"ok":ok}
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
			print("LOCATION_ALTERNATIVE ",row.id," ",record.tries[-1].ahead)
		readings.append(record)
	if checked.size()!=DAM_FRONTS.size():
		print("FAIL missing C02 fixtures: ",checked)
		quit(1)
		return
	var output:=OS.get_environment("FRONT_LANDINGS_DEST")
	if output.is_empty() and not scope_only:output="res://proof/natural-walk/checks/actual-landings.json"
	if not output.is_empty():
		var out:=FileAccess.open(output,FileAccess.WRITE)
		if out==null:
			push_error("Cannot open "+output)
			quit(2)
			return
		out.store_string(JSON.stringify(readings));out.close()
	print("FRONT_LANDINGS ",readings.size()-fails,"/",readings.size()," evaluated=",attempts," found_further=",moves," reservoir_only=",scope_only)
	quit(0 if fails==0 and (not scope_only or readings.size()==3) else 1)
