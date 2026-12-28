extends "res://tests/verify_round_island_walk.gd"
## Every optional --harbor camera landing uses the same unmodified controller.
## These isolated starts are never reported as a continuous walking route.
func _run()->void:
	var world=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	var data:Array=[]
	var fails:=0
	var max_move:=0.
	var max_shift:=0.
	var facings:Dictionary=world.QUAY_STARTS
	for id:String in facings:
		var pos:Vector3=facings[id][0]
		var visible:Vector3=facings[id][1]
		player.global_position=pos
		player.rotation.y=atan2(pos.x-visible.x,pos.z-visible.z)
		player.velocity=Vector3.ZERO
		await _wait(48)
		var end:Vector3=player.global_position
		var wet:bool=player.get("_inland").submerged(end)
		var dx:=_horizontal(end-pos).length()
		var dy:=end.y-pos.y
		var ok:bool=player.is_on_floor() and not player.is_flying and not wet and dx<.20 and absf(dy)<.38
		var step:=Vector3(0.,0.,0.)
		if player.is_on_floor():step=player.get_floor_normal()
		max_move=maxf(absf(dy),max_move)
		max_shift=maxf(dx,max_shift)
		if not ok:
			print("ENTRY_REVIEW ",id," at=",pos," stable=",end," horizontal=",dx," dy=",dy," wet=",wet," floor=",player.is_on_floor())
			fails+=1
		data.append({"id":id,"pos":[pos.x,pos.y,pos.z],"end":[end.x,end.y,end.z],"dx":dx,"dy":dy,"floor":player.is_on_floor(),"normal":step.y,"wet":wet,"ok":ok})
	var path:=OS.get_environment("PLOT_STARTS")
	if path=="":path="res://proof/breathing/optional-starts.json"
	var out:=FileAccess.open(path,FileAccess.WRITE)
	out.store_string(JSON.stringify(data));out.close()
	print("START_BOOK ",data.size()-fails,"/",data.size()," lateral=",max_shift," vert=",max_move)
	quit(0 if fails==0 else 1)
