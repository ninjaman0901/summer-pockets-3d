extends "res://tests/verify_round_island_walk.gd"
## 18 original roads and trails, every authored waypoint both ways. One initial
## dry placement per independent route; not one trip across discontinuous sites.
var active:=false
var old_foot:=Vector3.ZERO
var airborne_ticks:=0
var flying_ticks:=0
var largest:=0.
var distance:=0.
var num_frames:=0
var leg:=""
var trace:FileAccess
var prev:=Vector3.INF
func _trace()->void:
	if not active:return
	var new_foot:=player.global_position
	largest=maxf(largest,old_foot.distance_to(new_foot))
	distance+=_horizontal(old_foot-new_foot).length()
	num_frames+=1
	if not player.is_on_floor():airborne_ticks+=1
	if player.is_flying:flying_ticks+=1
	if trace and (prev==Vector3.INF or _horizontal(prev-new_foot).length()>.56):
		trace.store_line("%s,%d,%.4f,%.4f,%.4f,%d"%[leg,num_frames,new_foot.x,new_foot.y,new_foot.z,int(player.is_on_floor())])
		prev=new_foot
	old_foot=new_foot
func _run()->void:
	var host:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(host)
	await _wait(28)
	player=host.get_node("Player")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			trace=FileAccess.open(arg.trim_prefix("--trace="),FileAccess.WRITE)
			trace.store_line("name,frame,x,y,z,grounded")
	var data:Dictionary=preload("res://assets/village/terrain_contract.json").data
	physics_frame.connect(_trace)
	for label in data.trails:
		var path:=_positions(data.trails[label])
		player.global_position=path[0]+Vector3.UP*.32
		player.velocity=Vector3.ZERO
		await _wait(28)
		old_foot=player.position
		var start:=old_foot
		active=true
		for back in [false,true]:
			var before:=distance
			var first:=num_frames
			var loft:=airborne_ticks
			leg=label+("_back" if back else "_out")
			var ok:=await _go(path,false)
			var delta:=_horizontal(player.global_position-path[-1]).length()
			ok=ok and not player.is_flying and player.is_on_floor() and delta<.41
			if back:ok=ok and player.global_position.distance_to(start)<.484
			_expect(ok,"%s length=%.2fm frames=%d airborne=%d err=%.3f waypoints=%d end=%s"%[leg,distance-before,num_frames-first,airborne_ticks-loft,delta,path.size(),player.global_position])
			if not ok:break
			path.reverse()
		active=false
	if trace:trace.close()
	_expect(airborne_ticks==0 and flying_ticks==0 and largest<.16,"no unsupported or discontinuous travel")
	print("NETWORK ",passes,"/",checks," roads=",data.trails.size()," frames=",num_frames," length=",distance," air=",airborne_ticks," flight=",flying_ticks," max_step=",largest)
	quit(0 if passes==checks and checks==2*data.trails.size()+1 else 1)
