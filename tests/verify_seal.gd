extends "res://tests/verify_round_island_walk.gd"
## Validate actual independent imported shapes. No special collision layers.
var school:Node3D
var space:PhysicsDirectSpaceState3D
var failed:=0
var legprobe:=0
var worst:=0.
var minembed:=999.
var leastwall:=999.
var above_count:=0
var facebody:RID
var groundbody:RID
var deckbody:RID

func _ray(p:Vector3,q:Vector3,without:Array[RID]=[])->Dictionary:
	var query:=PhysicsRayQueryParameters3D.create(school.to_global(p),school.to_global(q),1)
	query.hit_back_faces=true
	var ex:Array[RID]=[player.get_rid()]
	ex.append_array(without)
	query.exclude=ex
	return space.intersect_ray(query)

func _height(q:Vector2,inside:=false)->float:
	var exclude:Array[RID]=[facebody]
	# Behind the wall in the buried strip the deck legitimately overhangs
	# the toe. Do not confuse its upper surface with exterior ground.
	if inside:exclude.append(deckbody)
	var hit:=_ray(Vector3(q.x,.065,q.y),Vector3(q.x,-11.,q.y),exclude)
	if q.y==20. and not hit.is_empty():
		var seam:=school.to_local(hit.position)
		var source:String=str(hit.collider.get_path())
		print("GATE SEAM ",source," ",seam)
		if absf(seam.y-.008)<.002 and ("SchoolBanks" in source or hit.rid==deckbody):
			return seam.y
	if hit.is_empty() or hit.rid!=groundbody:
		if failed<4:print("MISSING OR WRONG FLOOR ",q," ",hit.collider.get_path() if hit.has("collider") else "empty")
		failed+=1
		return -12.
	return school.to_local(hit.position).y

func _run()->void:
	var island=load("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player=island.get_node("Player")
	school=island.get_node("Landmarks/B03_School")
	_input_key(KEY_E,true)
	await _wait(2)
	_input_key(KEY_E,false)
	await _wait(72)
	_expect(island.get_node("Landmarks/CampusVerge/SchoolGate").open,"open gate before measuring its sill")
	space=player.get_world_3d().direct_space_state
	var things=island.get_node("Landmarks")
	var face=things.get_node("CampusPoolWall").find_child("PoolWallStructure",true,false)
	var ground=things.get_node("CampusEntryGround/GateRoad") as MeshInstance3D
	facebody=face.get_rid()
	deckbody=school.find_child("HillsideLimits",true,false).get_rid()
	groundbody=(ground.get_child(0) as StaticBody3D).get_rid()
	_expect(things.find_child("*SchoolClimb*",true,false)==null,"retired switchback, mesh and body all absent")
	_expect(things.get_node("LowerPoolLane").find_child("*Road*",true,false)==null,"no additional strip or collider under lower houses")
	_expect(things.get_node("CampusEntryGround").find_children("*","CollisionShape3D",true,false).size()==1,"single material-and-collision surface from gate through village")
	var geom:Array=ground.mesh.surface_get_arrays(0)
	var v:PackedVector3Array=geom[Mesh.ARRAY_VERTEX]
	var uv:PackedVector2Array=geom[Mesh.ARRAY_TEX_UV]
	var roads:=0
	var woods:=0
	var bad:=0
	var oldslot:=0
	var minside:=99.
	for i in v.size():
		var p:=v[i]
		if p.x>=-4. and p.x<=23. and p.z>=31. and p.z<=37.8:
			woods+=1
			if uv[i].x>=-.01:bad+=1
		if p.x>=-7.5 and p.x<=-5.15 and p.z>=33.22 and p.z<=35.52:
			oldslot+=1
			if uv[i].x>=-.01:bad+=1
		if p.z>30.1 and p.z<32.7 and p.x< -12.1 and p.x> -43.2:
			roads+=1
			minside=minf(minside,uv[i].x)
	print("ROAD_COVERAGE woods=",woods," retired throat=",oldslot," invalid=",bad," pool=",roads," margin=",minside," vertices=",v.size())
	_expect(woods>900 and oldslot>35 and bad==0,"no asphalt on the old left-hand spur or its throat, including the signed shader field")
	_expect(roads>2000 and minside>.3,"poolside path continuous across the former apron")
	var data:Dictionary=preload("res://assets/village/campus_pool_wall.json").data
	var chain:Array[Vector2]=[]
	for q in data.chain:chain.append(Vector2(q[0],q[1]))
	# Sample every 4cm. At each station, find the implicit intersection
	# between the slightly battered wall and the actual graded mesh.
	for i in range(0,4):
		var a:=chain[i]
		var b:=chain[i+1]
		var dl:float=a.distance_to(b)
		var tan:Vector2=(b-a)/dl
		var out:=Vector2(-tan.y,tan.x)
		var steps:=int(ceil(dl/.04))
		for j in range(steps):
			var t:float=(float(j)+.5)/steps
			var base:Vector2=a.lerp(b,t)
			if base.y<20.046:continue
			var pos:Vector2=base+out*.86
			var y:float=_height(pos)
			if y< -10.:continue
			for it in range(4):
				pos=base+out*(float(data.batter)*(.157-y))
				y=_height(pos+out*.034)
			if y< -10.:continue
			var here:=Vector3(pos.x,y,pos.y)
			var dir3:=Vector3(out.x,0.,out.y)
			var inner_y:=_height(pos-out*.035,true)
			var outer_y:=_height(pos+out*.114)
			var depth:float=y-lerpf(float(data.bedrock[i]),float(data.bedrock[i+1]),t)
			var height:float=.157-y
			var tol:=maxf(absf(inner_y-y),absf(outer_y-y))
			worst=maxf(worst,tol)
			minembed=minf(minembed,depth)
			leastwall=minf(leastwall,height)
			legprobe+=1
			# Exclude the floor itself. A through slit or a floating face fails
			# at least one of these two horizontal samples about the ground.
			for h in [.043,-.038]:
				var foot:Vector3=here+Vector3.UP*h
				var hit:=_ray(foot+dir3*.185,foot-dir3*.178,[groundbody])
				if hit.is_empty() or hit.rid!=facebody:
					if failed<6:print("WALL NOT SUPPORTED ",i," ",here," ",h," ",hit)
					failed+=1
				else:above_count+=1
			if tol>.055 or depth<.24:
				if failed<6:print("FOOT DELTA ",here," grade=",tol," depth=",depth)
				failed+=1
	print("POOL_SEAL ",legprobe," stations; cross-rays=",above_count," largest_delta=",worst," smallest_embed=",minembed," lowest_wall=",leastwall," failures=",failed)
	_expect(legprobe>1100 and above_count==2*legprobe and failed==0,"every tested front, chamfer and side toe has real physical contact across the grade")
	var points:Array=[[-14.174,29.7],[-7.01,29.81],[-9.15,31.84],[-13.96,31.82],[-12.33,26.7],[-13.2,29.4],[-11.1,28.55],[-11.24,29.47],[-31.,31.3],[-41.43,31.15]]
	var crossings:=0
	for pt in points:
		var at:=Vector3(pt[0],.07,pt[1])
		var floor0:=_ray(at,at-Vector3.UP*9.)
		var badfloor:=_ray(at,at-Vector3.UP*9.,[groundbody])
		if not badfloor.is_empty() or floor0.is_empty() or floor0.rid!=groundbody:
			print("WRONG LAYER ",pt," ",floor0," ",badfloor)
			crossings+=1
	_expect(crossings==0,"no exposed slabs or secondary collider at the reported holes")
	var ramp:Array=preload("res://assets/village/lower_lane.json").data.route
	var start:float=0.
	var prev:float=0.
	var maxgrade:=0.
	var pos0:=Vector2.ZERO
	var flip:=0.
	for i in ramp.size():
		var p:=Vector2(ramp[i][0],ramp[i][2])
		var y:float=_height(p)
		if i==0:start=y
		else:
			var rate:float=(prev-y)/p.distance_to(pos0)
			maxgrade=maxf(maxgrade,rate)
			flip=maxf(flip,-rate)
		prev=y
		pos0=p
	print("TRUE GRADE ",maxgrade," reverse=",flip," drop=",start-prev)
	_expect(maxgrade<.265 and flip<.001 and start-prev>3.82 and failed==0,"no uphill kick or vertical discontinuity from gate to house")
	print("SEAL_QA ",passes,"/",checks)
	quit(0 if checks==passes else 3)

