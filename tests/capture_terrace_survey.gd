extends SceneTree
## Fixed-position elevated overview only. Not a ground-level movement test.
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
	var actual:=cam.global_transform
	var aim:=-actual.basis.z
	var focus:=v.normalized()
	var viewport:=root.get_visible_rect().size
	print("CAPTURE ",name_," eye=",actual.origin," forward=",aim," FOV=",cam.fov," viewport=",viewport)
	if actual.origin.distance_to(at)>.004 or (focus-aim).length()>.0003 or absf(fov-cam.fov)>.001 or viewport!=Vector2(1280,720):
		push_error("Capture transform mismatch: "+name_)
		success=false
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
	var input:="res://proof/harbor-ridge/poses.json"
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
	for pose in poses:
		if pose.size()!=8 or not String(pose[0]).is_valid_identifier():
			success=false
			continue
		var org:=Vector3(pose[1],pose[2],pose[3])
		await render(pose[0],org,Vector3(pose[4],pose[5],pose[6]),pose[7])
	quit(0 if success else 1)
