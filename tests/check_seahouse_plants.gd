extends "res://tests/verify_forest_fit.gd"
## No renderer needed: use the authoritative pre-submit transform arrays
## for roadside trees, grass, rocks and brush, not dummy-driver MultiMeshes.
## FOREST_SCAN=/path/to/scratch/key ... --headless --script ... .
## Feed the resulting .mesh to tools/forest_scan.cc for body & eye testing.
func _run()->void:
	var scratch:=OS.get_environment("FOREST_SCAN")
	if not scratch.is_absolute_path():
		push_error("Provide an absolute scratch prefix as FOREST_SCAN")
		quit(2)
		return
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(48)
	player=island.get_node("Player")
	space=player.get_world_3d().direct_space_state
	area=PhysicsShapeQueryParameters3D.new()
	area.exclude=[player.get_rid()]
	area.collision_mask=1
	var capsule:=CapsuleShape3D.new()
	capsule.radius=.29
	capsule.height=1.61
	area.shape=capsule
	serial=FileAccess.open(scratch+".mesh",FileAccess.WRITE)
	var tour:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://tests/seahouse_doors.json"))
	for k:String in ["Hm64","Hm65","Hm66","west","east"]:
		_sample_path(k,tour[k],.437)
	serial.store_pascal_string("")
	var land:=island.find_child("RoadsideDressing",true,false)
	var near_count:=0
	var transforms:Array=[]
	var box:=AABB(Vector3(-111.5,.4,-209.5),Vector3(26.9,13.4,17.3))
	for key:String in land._batches:
		var kind:=String(key.split("/")[0])
		var part:Mesh=land._mesh[kind]
		var local_box:=part.get_aabb()
		var buf:=PackedFloat32Array()
		for pose:Transform3D in land._batches[key]:
			if not box.intersects(pose*local_box):continue
			near_count+=1
			buf.append_array(_tr(pose))
			transforms.append([key,Array(_tr(pose))])
		if buf.size()>0:_triangle(key,part,buf)
	var listing:=FileAccess.open(scratch+".placements",FileAccess.WRITE)
	listing.store_string(JSON.stringify(transforms))
	listing.close()
	for it in island.find_children("*","MeshInstance3D",true,false):
		var mesh:=it as MeshInstance3D
		if not mesh.mesh or not mesh.is_visible_in_tree() or not _plant_mesh(String(mesh.name)):continue
		if not box.intersects(mesh.global_transform*mesh.mesh.get_aabb()):continue
		var key:=String(mesh.get_parent().name)+"/"+String(mesh.name)
		_triangle(key,mesh.mesh,_tr(mesh.global_transform))
	serial.store_pascal_string("")
	serial.close()
	print("BEACH_HEELS roads=",routes," probes=",points," imprecise=",missing," intrusions=",floor_blocked," nearby_instances=",near_count," batches=",batches)
	quit(0 if missing==0 and floor_blocked==0 and routes==5 and batches>0 else 1)
