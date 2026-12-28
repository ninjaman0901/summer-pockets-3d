extends "res://tests/verify_round_island_walk.gd"
## Broad-phase front/landmark measurement, not a walking test. Uses real
## instantiated bodies and a clone of the normal player capsule. Imported files,
## runtime relabelling and disabled collision nodes are distinguished.
var live:Array=[]
var used:Dictionary={}
var spaces:PhysicsDirectSpaceState3D
var probe:=PhysicsShapeQueryParameters3D.new()
var height:=1.80
var r:=.29
var rays:=0
var caps:=0
var floor_count:=0
func _install(n:Node)->void:
	var file:=n.scene_file_path
	if file.ends_with(".glb") and n is Node3D:
		var pos:Vector3=n.global_position
		var rot:Vector3=n.global_rotation_degrees
		var visuals:=0
		var bodies:=0
		var disabled:=0
		for mesh:MeshInstance3D in n.find_children("*","MeshInstance3D",true,false):
			if mesh.is_visible_in_tree():visuals+=1
		for shape:CollisionShape3D in n.find_children("*","CollisionShape3D",true,false):
			if not shape.disabled:bodies+=1
			else:disabled+=1
		used[file]=used.get(file,0)+1
		live.push_back({"file":file,"path":str(n.get_path()),"pos":[pos.x,pos.y,pos.z],"angle":rot.y,"visuals":visuals,"bodies":bodies,"disabled":disabled})
	for child:Node in n.get_children():_install(child)
func _cast(pt:Vector3,pad:float)->Dictionary:
	rays+=1
	var ray:=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*pad,pt-Vector3.UP*5.,player.collision_mask,[player.get_rid()])
	var out:=spaces.intersect_ray(ray)
	if not out:return {}
	var pos:Vector3=out.position
	var normal:Vector3=out.normal
	var path:String=str(out.collider.get_path())
	if player.get("_inland").submerged(pos) or pos.y<-.015:return {"wet":true,"path":path}
	if normal.y<.701:return {"steep":normal.y,"path":path}
	var clearance:=.046+r*(1./normal.y-1.)
	probe.transform=Transform3D(Basis.IDENTITY,pos+Vector3.UP*(height/2.+clearance))
	var blockers:=spaces.intersect_shape(probe,4)
	caps+=1
	var note:String=""
	if blockers:
		for b in blockers:note+=" "+str(b.collider.get_path())
	else:floor_count+=1
	return {"pt":[pos.x,pos.y,pos.z],"free":not blockers,"ny":normal.y,"bottom":path,"obstacles":note}
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(47)
	player=world.get_node("Player")
	_install(world)
	spaces=player.get_world_3d().direct_space_state
	var cs:CollisionShape3D=player.find_children("*","CollisionShape3D",true,false)[0]
	var cap:=cs.shape as CapsuleShape3D
	if not cap:
		print("FAIL capsule not found")
		quit(1)
		return
	height=cap.height
	r=cap.radius
	probe.shape=cap
	probe.exclude=[player.get_rid()]
	probe.collision_mask=player.collision_mask
	var records:Array=[]
	var targets:Array=JSON.parse_string(FileAccess.get_file_as_string("res://proof/natural-walk/checks/doors-xz.json"))
	for row:Dictionary in targets:
		var a:=Vector3(row.xyz[0],row.xyz[1],row.xyz[2])
		var f:=Vector3(row.normal[0],0,row.normal[1])
		var t:=Vector3(f.z,0,-f.x)
		var tests:Array=[]
		var control:=_cast(a,.73)
		for ahead:float in [.40,.67,1.01,1.44,2.05]:
			for dx:float in [0.,-.51,.51,-1.0,1.0]:
				var res:=_cast(a+f*ahead+dx*t,.70)
				res.s=dx
				res.u=ahead
				tests.push_back(res)
		records.append({"id":row.id,"axis":control,"fronts":tests})
	var dest:=FileAccess.open("res://proof/natural-walk/checks/live-lots.json",FileAccess.WRITE)
	dest.store_string(JSON.stringify({"locations":records,"installed":live,"used":used,"height":height,"radius":r,"rays":rays,"caps":caps,"free":floor_count}))
	dest.close()
	var ok:=len(records)==len(targets) and rays==26*len(targets) and caps>0 and not used.is_empty()
	print("FRONT_PROBE census=",len(records)," rays=",rays," capsules=",caps," free=",floor_count," radius=",r," height=",height," live references=",used.size()," placements=",live.size())
	quit(0 if ok else 1)
