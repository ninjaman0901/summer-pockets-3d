extends SceneTree
## Rendering only. Raycast each actual standing surface + 1.65 m at the same XZ and angles.
## This script deliberately freezes the body; it is NOT a movement test.
## See verify_perimeter, verify_forest_fit and verify_seawall_contacts.
var player:CharacterBody3D
var world:Node
var cam:Camera3D
var dest:=OS.get_environment("SHOT")
var success:=true

func _initialize()->void:
	start.call_deferred()

func render(name_:String,at:Vector3,target:Vector3,fov:float)->void:
	player.global_position=at-Vector3.UP*1.65
	var v:=target-at
	player.rotation.y=atan2(-v.x,-v.z)
	player.get_node("LookPivot").rotation.x=atan2(v.y,Vector2(v.x,v.z).length())
	cam.fov=fov
	for j in 2:
		await process_frame
		RenderingServer.force_draw(false,1./60.)
	var im:=root.get_texture().get_image()
	if im==null or im.save_png(dest.path_join(name_+".png"))!=OK:
		push_error("Frame not written: "+name_)
		success=false
	else:print("VIEW ",name_," ",at,"->",target," vertical_fov=",fov)

func start()->void:
	if DisplayServer.get_name()=="headless" or not dest.is_absolute_path() or DirAccess.make_dir_recursive_absolute(dest)!=OK:
		push_error("Use a real renderer and set SHOT to a new absolute output directory.")
		quit(2)
		return
	var input:="res://proof/kato-slope/poses.json"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--poses="):input=arg.trim_prefix("--poses=")
	var poses:Variant=JSON.parse_string(FileAccess.get_file_as_string(input))
	if not poses is Array or not poses.size():
		push_error("Missing camera list")
		quit(2)
		return
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	world=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(world)
	player=world.get_node("Player")
	player.set_process_unhandled_input(false)
	player.photo_mode_changed.emit(true)
	for j in 40:await physics_frame
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	cam=root.get_camera_3d()
	player.set_physics_process(false)
	world.get_node("SchoolAscent").set_physics_process(false)
	world.get_node("SchoolAscent").set_process(false)
	# Diagnostic pass does not affect runtime or the normal comparison. Show
	# physical soil/resident retaining wall only; there can be no foliage mask.
	if "--bare" in OS.get_cmdline_user_args():
		for item in world.find_children("*","GeometryInstance3D",true,false):
			if item is MultiMeshInstance3D:
				item.visible=false
				continue
			var n:=String(item.get_path())
			if not ("/IslandTerrain/" in n or "/SchoolBanks/" in n or "/GateRoad" in n or "/CampusPoolWall/" in n or "/HarborRidgeStudy/" in n):
				item.visible=false
	for pose in poses:
		if pose.size()!=8 or not String(pose[0]).is_valid_identifier():
			success=false
			continue
		var org:=Vector3(pose[1],pose[2],pose[3])
		if pose[0].begins_with("aerial"):
			await render(pose[0],org,org+Vector3(pose[4],pose[5],pose[6]),pose[7])
			continue
		var ray:=PhysicsRayQueryParameters3D.create(org,Vector3(org.x,-6.,org.z),1,[player.get_rid()])
		var hit:=player.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty():
			push_error("No standing surface for "+pose[0])
			success=false
			continue
		var eye:Vector3=hit.position+Vector3.UP*1.65
		print("FLOOR ",pose[0]," ",hit.collider.get_path()," ",hit.position)
		await render(pose[0],eye,eye+Vector3(pose[4],pose[5],pose[6]),pose[7])
	quit(0 if success else 1)
