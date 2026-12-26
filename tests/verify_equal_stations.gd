extends "res://tests/verify_grade_profile.gd"
## Equal arc-length runs (5 cm) on actual colliders at the centre and 40 cm
## from the battered wall. The road edge is shorter than the centreline.
var count:=0
func _section(tag:String,line:Array[Vector2],limit:float,minimum:float)->void:
	var distances:Array[float]=[0.]
	for i in range(1,line.size()):distances.append(distances[-1]+line[i].distance_to(line[i-1]))
	var last:=0.
	var ystart:=0.
	var local_step:=0.
	var reverse:=0.
	var high:=0.
	var profile:Array=[]
	var j:=0
	var n:=ceili(distances[-1]/.05)
	var last_s:=0.
	for i in range(n+1):
		var dist:=minf(.05*i,distances[-1])
		while j<line.size()-2 and distances[j+1]<dist:j+=1
		var p:=line[j].lerp(line[j+1],inverse_lerp(distances[j],distances[j+1],dist))
		var y:=_top(p)
		count+=1
		if i==0:ystart=y
		else:
			local_step=maxf(local_step,absf(y-last))
			high=maxf(high,(last-y)/maxf(.00001,dist-last_s))
			reverse=maxf(reverse,y-last)
		if i%20==0 or i==n:profile.append([snappedf(dist,.001),snappedf(ystart-y,.001)])
		last=y
		last_s=dist
	print("SECTION ",tag," [metres, drop] ",profile)
	print("SECTION ",tag," max rise=",reverse," max step=",local_step," grade=",high," n=",n+1)
	_expect(ystart-last>minimum and high<limit and reverse<.001,"no reverse, shelf or concealed drop in "+tag)
func _run()->void:
	var world:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(world)
	await _wait(24)
	player=world.get_node("Player")
	school=world.get_node("Landmarks/B03_School")
	space=player.get_world_3d().direct_space_state
	var ground=world.get_node("Landmarks/CampusEntryGround/GateRoad")
	groundbody=(ground.get_child(0) as StaticBody3D).get_rid()
	_input_key(KEY_E,true)
	await _wait(2)
	_input_key(KEY_E,false)
	await _wait(76)
	_expect(world.get_node("Landmarks/CampusVerge/SchoolGate").open,"door open")
	var mid:Array[Vector2]=[]
	for q in preload("res://assets/village/lower_lane.json").data.route:
		mid.append(Vector2(q[0],q[2]))
	_section("mid",mid,.264,3.99)
	var edge:Array[Vector2]=[]
	var pts: Array[Vector2]=[Vector2(-14.18,20.),Vector2(-14.18,25.72),Vector2(-17.2,28.55),Vector2(-19.39,28.55)]
	# Miter at each join is the intersection of both actual offset planes.
	var diag:Vector2=(pts[2]-pts[1]).normalized().orthogonal()
	var tx:=Vector2(1.,0.)
	var tz:=Vector2(0.,1.)
	var norm:Array[Vector2]=[tx,(tx+diag)/(1.+tx.dot(diag)),(diag+tz)/(1.+diag.dot(tz)),tz]
	for i in range(3):
		var n:=ceili(pts[i].distance_to(pts[i+1])/.043)
		for j in range(0 if i==0 else 1,n+1):
			var t:=float(j)/n
			var base:=pts[i].lerp(pts[i+1],t)
			var miter:=norm[i].lerp(norm[i+1],t)
			var p:=base+miter
			for k in range(4):
				var y:=_top(p)
				p=base+miter*(.40+.115*(.157-y))
			edge.append(p)
	_section("near wall",edge,.511,3.78)
	_expect(unexpected==0,"no surrogate ground in either section")
	print("EQUAL_STATIONS ",passes,"/",checks," n=",count," unexpected=",unexpected)
	quit(0 if checks==passes else 3)

