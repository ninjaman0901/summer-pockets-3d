extends SceneTree
## Batch equivalent of the individual run-cape.sh --proof entry checks.
## These are independent start poses, not a walk. Use verify_shop_walk.gd
## for the separate input-driven travel test. No other camera, scene or HUD.
func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var out := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):
			out=arg.trim_prefix("--out=")
	if out.is_empty() or not out.is_absolute_path() or DisplayServer.get_name()=="headless" or DirAccess.make_dir_recursive_absolute(out)!=OK:
		push_error("Use a rendered display and --out=/absolute/path")
		quit(2)
		return
	var island:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(island)
	var player:=island.get_node("Player") as CharacterBody3D
	var gallery:=island.get_node("CapeView")
	var eye:=player.get_node("LookPivot/Camera3D") as Camera3D
	player.set_process_unhandled_input(false)
	player.photo_mode_changed.emit(true)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	for frame in range(20):
		await physics_frame
	var n:=0
	for key in ["shopwalk","seaboard","split","lower","shoproad","reverse","shop","flag","eaves"]:
		var pose:Array=island.QUAY_STARTS[key]
		player.position=pose[0]
		player.velocity=Vector3.ZERO
		var height:float=pose[3] if pose.size()>3 else 1.65
		player.get_node("LookPivot").position.y=height
		var view:Vector3=pose[1]-player.position-Vector3.UP*height
		player.rotation.y=atan2(-view.x,-view.z)
		player.get_node("LookPivot").rotation.x=atan2(view.y,Vector2(view.x,view.z).length())
		eye.fov=pose[2]
		for tick in range(12):
			await physics_frame
		var ok:=player.is_on_floor() and player.position.distance_to(pose[0])<.15 and eye==root.get_camera_3d()
		ok=ok and eye.global_position.direction_to(pose[1]).dot(-eye.global_basis.z)>.999 and absf(eye.fov-pose[2])<.005
		ok=ok and absf(eye.global_position.y-player.position.y-height)<.005
		if key=="seaboard":
			gallery.set_view(6)
			ok=ok and gallery.gallery==root.get_camera_3d() and not player.is_physics_processing()
		for i in range(4):
			await RenderingServer.frame_post_draw
		var image:=root.get_texture().get_image()
		ok=ok and image.get_size()==Vector2i(1280,720) and image.save_jpg(out+"/"+key+".jpg",.955)==OK
		if key=="seaboard":
			gallery.set_view(0)
			for tick in range(6):
				await physics_frame
			ok=ok and player.is_on_floor() and root.get_camera_3d()==eye
		print("SHOP_VIEW ",key," feet=",player.position," fov=",eye.fov," ok=",ok)
		if ok:n+=1
	var atlas:=island.find_child("IslandAtlas",true,false) as Control
	atlas.show()
	atlas.queue_redraw()
	for i in range(4):
		await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(out+"/map.png")==OK:n+=1
	print("SHOP_FRAMES ",n,"/10")
	quit(0 if n==10 else 1)
