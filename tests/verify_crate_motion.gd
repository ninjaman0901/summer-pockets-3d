extends SceneTree
## Real GPU readback. 18 small lateral shifts, 4 stationary frames.
## Compare the same projected points on exposed wood, excluding the box above.
var player:CharacterBody3D
var world:Node
var cam:Camera3D
var dest:=OS.get_environment("WALL_PROOF")
func _initialize():
	if not dest.is_absolute_path() or DisplayServer.get_name()=="headless":
		printerr("Use a real display and WALL_PROOF set to an absolute output directory.")
		quit(2)
		return
	start.call_deferred()
func render(name_:String,at:Vector3,target:Vector3,fov:=65.0,loops:=2):
	player.global_position=at-Vector3.UP*1.65
	var v:=target-at
	player.rotation.y=atan2(-v.x,-v.z)
	player.get_node("LookPivot").rotation.x=atan2(v.y,Vector2(v.x,v.z).length())
	cam.fov=fov
	for j in loops:
		await process_frame
		RenderingServer.force_draw(false,1./60.)
	if not name_.is_empty():
		var im:=root.get_texture().get_image()
		assert(im!=null)
		assert(im.save_png(dest.path_join(name_+".png"))==OK)
		print("VIEW ",name_," ",at,"->",target)
func start():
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
	var school:Node3D=world.get_node("Landmarks/B03_School")
	DirAccess.make_dir_recursive_absolute(dest)
	await render("full",school.to_global(Vector3(8.78,9.68,-9.63)),school.to_global(Vector3(9.27,9.13,-5.85)),65.,6)
	var data:=[]
	for k in 22:
		var dx:=0.079*sin(TAU*k/22.0) if k<18 else 0.
		var dz:=0.044*sin(2.*TAU*k/22.0) if k<18 else 0.
		var eye:=Vector3(8.78+dx,9.68,-9.63+dz)
		await render("frame%02d"%k if k in [0,1,2,6,15,18,21] else "",school.to_global(eye),school.to_global(Vector3(9.27,9.13,-5.85)),65.,1)
		var im:=root.get_texture().get_image()
		var row:=[]
		for b in 9:
			for i in range(-2,3):
				var xx:=10.726+(b-4)*1.175/9.+i*.019
				for j in range(19):
					var zz:=-7.316+j*.041
					if zz>-7.22 and xx<10.912: continue
					var uv:=cam.unproject_position(school.to_global(Vector3(xx,8.87,zz)))
					if not Rect2(Vector2.ZERO,im.get_size()).has_point(uv): continue
					var rgb:=im.get_pixelv(Vector2i(uv))
					row.append(roundf(rgb.get_luminance()*2550.)*.1)
		data.append(row)
	var out=FileAccess.open(dest.path_join("crate-series.json"),FileAccess.WRITE)
	out.store_string(JSON.stringify(data))
	out.close()
	print("FLASH ",data.size()," frames, ",data[0].size()," lid samples.")

	# Repeat the estimated original viewpoints without baking the reference
	# into the level. These are QA cameras, not continuous movement tests.
	var poses=JSON.parse_string(FileAccess.get_file_as_string("res://tests/seawall_eyes.json"))
	for pose in poses:
		await render(pose[0],Vector3(pose[1],pose[2],pose[3]),Vector3(pose[4],pose[5],pose[6]),pose[7])
	var spans:Array[float]=[]
	var frozen:=0.
	for j in data[0].size():
		var lo:=255.
		var hi:=0.
		for k in 18:
			lo=minf(lo,data[k][j])
			hi=maxf(hi,data[k][j])
		spans.append(hi-lo)
		for k in range(19,22):
			frozen=maxf(frozen,absf(data[k][j]-data[18][j]))
	spans.sort()
	var med:=spans[spans.size()/2]
	var p95:=spans[int((spans.size()-1)*.95)]
	print("CRATE_MOTION median=",med," p95=",p95," static=",frozen)
	quit(0 if spans.size()>350 and med<10. and p95<17. and frozen<3. else 1)
