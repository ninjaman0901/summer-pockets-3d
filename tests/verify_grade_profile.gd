extends "res://tests/verify_seal.gd"
## Independent cross-slope profile in the imported world. Does not sample the
## authoring height function or assume that the requested y equals the ground.
var unexpected:=0
func _top(p:Vector2)->float:
	var a:=Vector3(p.x,.149,p.y)
	var hit:=_ray(a,a-Vector3.UP*12.15)
	if hit.is_empty():
		unexpected+=1
		return -100.
	var y:=school.to_local(hit.position).y
	if hit.rid!=groundbody and not (p.y<=20.001 and absf(y-.008)<.002):
		unexpected+=1
		if unexpected<6:print("UNEXPECTED ",p," ",hit.collider.get_path()," y=",y)
	return y
func _run()->void:
	var world:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(world)
	await _wait(24)
	player=world.get_node("Player")
	school=world.get_node("Landmarks/B03_School")
	space=player.get_world_3d().direct_space_state
	var ground=world.get_node("Landmarks/CampusEntryGround/GateRoad")
	groundbody=(ground.get_child(0) as StaticBody3D).get_rid()
	_expect(world.get_node("SchoolAscent").marker==11,"within gate handle range, no movement yet")
	_input_key(KEY_E,true)
	await _wait(2)
	_input_key(KEY_E,false)
	await _wait(76)
	_expect(world.get_node("Landmarks/CampusVerge/SchoolGate").open,"normal E interaction and rotation")
	var info:Dictionary=preload("res://assets/village/lower_lane.json").data
	var line:Array[Vector2]=[]
	for q in info.route:
		if q[2]>31.4:break
		line.append(Vector2(q[0],q[2]))
	var n:=0
	for offset in [-.90,-.45,0.,.45,.90]:
		var prev:=Vector2.ZERO
		var old:=0.
		var near_y:=0.
		var hi:=0.
		var lo:=99.
		var dist:=0.
		var uphill:=0.
		for i in line.size()-1:
			var along:=line[i+1]-line[i]
			var steps:=ceili(along.length()/.065)
			var incoming:Vector2=(line[i]-line[i-1]).normalized() if i>0 else along.normalized()
			var outgoing:Vector2=(line[i+2]-line[i+1]).normalized() if i+2<line.size() else along.normalized()
			var start_normal:Vector2=(incoming+along.normalized()).normalized().orthogonal()
			var end_normal:Vector2=(outgoing+along.normalized()).normalized().orthogonal()
			var begin:Vector2=line[i]+start_normal*float(offset)
			var end:Vector2=line[i+1]+end_normal*float(offset)
			for j in range(0 if i==0 else 1,steps+1):
				var p:=begin.lerp(end,float(j)/steps)
				var y:=_top(p)
				if i+j==0:
					near_y=y
				else:
					var run:=prev.distance_to(p)
					var grade:float=(old-y)/run
					hi=maxf(hi,grade)
					lo=minf(lo,grade)
					uphill=maxf(uphill,y-old)
					dist+=run
				prev=p
				old=y
				n+=1
		print("PROFILE offset=",offset," length=",dist," elevation change=",old-near_y," min/max fall=",lo,"/",hi," uphill_step=",uphill)
		_expect(uphill<.00015 and hi<.34 and near_y-old>3.97,"continuously down on offset "+str(offset))
	var y0:=_top(Vector2(-8.35,20.))
	var home=info.homes[0]
	var y1:=_top(Vector2(home[0],home[2]))
	var closest=info.plot_details[0]
	print("FIRST HOME gate=",y0," road=",y1," doorstep=",closest.pad[4]," ridge=",closest.ridge," eye above ridge=",y0+1.65-float(closest.ridge))
	_expect(y0-y1>3.98 and float(closest.ridge)<y0+.48,"first house outside ground is lower, roof is below a standing gate eye")
	for k in [0,1,2,5,8,11,13]:
		var h=info.homes[k]
		var actual:=_top(Vector2(h[0],h[2]))
		print("HOUSE ",k+1," ground=",actual," gate drop=",y0-actual," roof=",info.plot_details[k].ridge)
		_expect(absf(float(h[1])-actual)<.012,"actual threshold on grade "+str(k+1))
	# Unlike looking down from an upper gallery, these are the ground
	# levels on either side of the turn as seen by a visitor on foot.
	for pos in [Vector2(-13.75,25.72),Vector2(-17.20,29.15),Vector2(-24.03,29.37),Vector2(-33.17,29.44),Vector2(-41.72,29.54)]:
		print("WALL perceived height at ",pos," ",.157-_top(pos))
	_expect(unexpected==0,"only the true surface under all five tracks")
	print("PROFILE CHECKS ",passes,"/",checks," samples=",n," wrong_surface=",unexpected)
	quit(0 if passes==checks else 3)

