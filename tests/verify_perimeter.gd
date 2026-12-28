extends "res://tests/verify_lane_walk.gd"
## Continuous journey from the shipping quay bookmark and back to it.
## Only input and yaw are changed. No position writes, checkpoints or flight.
## Use --harbor=quay [--reverse] [--trace=/absolute/file.csv].
var airborne:=0
var high=0.
var climb:=0.
var fall:=0.
var highest_slope:=0.
var joins:=[]
var origin:Vector3
var oldp:Vector3
func _observe():
	if not sampling:return
	var p:=player.position
	if not player.is_on_floor():airborne+=1
	var d:=p-oldp
	var length:=Vector2(d.x,d.z).length()
	if length>.044:highest_slope=maxf(highest_slope,absf(d.y)/length)
	oldp=p
	if d.y>0:climb+=d.y
	else:fall-=d.y
	high=maxf(high,p.y)
func _journey(label:String,route:Array[Vector3],fast:bool=true)->bool:
	phase=label
	var before_m:=travelled
	var before_f:=frames
	var before_air:=airborne
	var keep:Array[Vector3]=[route[0]]
	for i in range(1,route.size()-1):
		if _horizontal(keep[-1]-route[i]).length()>1.21:keep.append(route[i])
	keep.append(route[-1])
	var ok:=await _go(keep,fast)
	var err:=player.position.distance_to(route[-1])
	ok=ok and err<.405 and not player.is_flying and player.is_on_floor()
	_expect(ok,"%s met=%.3f frames=%d airborne=%d err=%.3f actual=%s"%[label,travelled-before_m,frames-before_f,airborne-before_air,err,player.position])
	joins.append([label,err,airborne-before_air])
	if not ok:_finish()
	return ok
func _run()->void:
	var stage:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(stage)
	await _wait(36)
	player=stage.get_node("Player")
	var reverse:=OS.get_cmdline_user_args().has("--reverse")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--trace="):
			trace=FileAccess.open(arg.trim_prefix("--trace="),FileAccess.WRITE)
			trace.store_line("name,frame,x,y,z,grounded")
	origin=player.position
	_expect(origin.distance_to(Vector3(-520.3092,1.462,-338.8))<.11 and player.is_on_floor() and not player.is_flying,"shipping quay spawn")
	var route:Dictionary=preload("res://assets/village/coast_walk.json").data
	var edges:Array=route.loop.duplicate(true)
	var first:=_positions(edges[0].points)
	var closest:=_nearest_index(first,origin)
	var ends:Array[Vector3]=first.slice(0,closest+1)
	ends.append(origin)
	var begin:Array[Vector3]=first.slice(closest)
	begin.push_front(origin)
	var legs:Array=[["quay_depart",begin]]
	for i in range(1,edges.size()):legs.append([edges[i].key,_positions(edges[i].points)])
	legs.append(["quay_finish",ends])
	if reverse:
		legs.reverse()
		for l in legs:l[1].reverse()
	prior=origin
	oldp=origin
	sampling=true
	physics_frame.connect(_sample)
	physics_frame.connect(_observe)
	for l in legs:
		if not await _journey(l[0],l[1]):return
	var close:=player.position.distance_to(origin)
	print("SEAWALL_AUDIT reverse=",reverse," distance_m=",travelled," closure_m=",close," frames=",frames," flight=",lift_off," air=",airborne," largest_tick=",max_frame_distance," peak_tick_grade=",highest_slope," y_min=",min_height," y_max=",high," +m=",climb," -m=",fall)
	_expect(close<.34 and absf(travelled-3266.397)<18. and joins.size()==legs.size() and airborne==0 and lift_off==0,"actual closed circuit, all coast interfaces reached")
	_finish()
